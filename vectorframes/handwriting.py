"""Letters of one line, as a hand writes them: `strokes("REPO", x=540, y=900, size=200)` gives a path that a pencil can follow.

Capitals (small letters are written as capitals), Spanish accents, figures and signs. For set text there is `Text`; this is for what is drawn before the viewer.
"""

from __future__ import annotations

import random
import unicodedata

from vectorframes.pathmath import bounds, place

__all__ = ["strokes", "width"]

# each sign in a box 100 high (0 the top of the capitals, 100 the line), in the order in which the hand draws it
_O = "M40 0C-14 0 -14 100 40 100C94 100 94 0 40 0"
GLYPHS = {
    "A": "M0 100L35 0L70 100M14 64H56", "B": "M2 100V0H32C66 0 66 46 32 47H4M32 47C74 47 74 100 32 100H2", "C": "M68 20C56 -4 4 -14 4 50C4 114 56 104 68 80",
    "D": "M2 0V100M2 0H24C84 0 84 100 24 100H2", "E": "M58 0H2V100H60M2 48H48", "F": "M58 0H2V100M2 48H46", "G": "M68 20C56 -4 4 -14 4 50C4 114 68 108 70 56H42",
    "H": "M2 0V100M66 0V100M2 50H66", "I": "M2 0V100", "J": "M44 0V70C44 110 4 108 2 74", "K": "M2 0V100M60 0L4 60M22 42L64 100", "L": "M2 0V100H54",
    "M": "M0 100L8 0L42 70L76 0L84 100", "N": "M2 100V0L64 100V0", "O": _O, "P": "M2 100V0H32C70 0 70 54 32 54H2", "Q": _O + "M48 72L78 108",
    "R": "M2 100V0H32C68 0 68 50 32 50H2M30 50L62 100", "S": "M56 14C44 -8 4 -6 4 24C4 54 60 44 60 76C60 108 10 108 0 84", "T": "M0 0H68M34 0V100",
    "U": "M2 0V64C2 112 64 112 64 64V0", "V": "M0 0L34 100L68 0", "W": "M0 0L22 100L46 20L70 100L92 0", "X": "M0 0L62 100M62 0L0 100", "Y": "M0 0L32 46L64 0M32 46V100",
    "Z": "M2 0H60L0 100H62",
    "0": "M32 0C-10 0 -10 100 32 100C74 100 74 0 32 0", "1": "M0 22L26 0V100", "2": "M2 24C4 -10 60 -8 56 28C54 48 16 74 0 100H60", "3": "M2 10C20 -10 58 0 54 24C52 44 32 46 22 46C40 46 62 52 60 76C56 108 12 106 0 86",
    "4": "M46 100V0L0 68H64", "5": "M54 0H8L4 44C22 32 60 36 60 68C60 104 16 108 0 88", "6": "M52 4C20 10 2 40 2 70C2 108 60 110 60 72C60 36 14 38 4 64", "7": "M0 0H58L20 100",
    "8": "M32 46C-8 40 0 0 32 0C64 0 72 40 32 46C-14 54 -6 100 32 100C70 100 78 54 32 46", "9": "M10 98C42 92 60 60 58 30C56 -8 0 -10 0 28C0 64 46 62 56 36",
    ".": "M2 97L3 100", ",": "M6 94L0 114", ":": "M2 42L3 45M2 95L3 98", ";": "M6 42L7 45M6 94L0 114", "!": "M2 0V68M2 96L3 99", "¡": "M2 32V100M2 1L3 4",
    "?": "M2 22C4 -10 54 -8 52 24C50 46 26 44 26 70M26 96L27 99", "¿": "M52 78C50 110 0 108 2 76C4 54 28 56 28 30M28 1L27 4", "-": "M0 54H38", "_": "M0 104H56", "+": "M0 54H48M24 30V78", "=": "M0 42H46M0 66H46",
    "/": "M40 -6L0 106", "%": "M58 0L8 100M14 0C-4 0 -4 32 14 32C32 32 32 0 14 0M54 68C36 68 36 100 54 100C72 100 72 68 54 68", "$": "M56 14C44 -8 4 -6 4 24C4 54 60 44 60 76C60 108 10 108 0 84M30 -14V114",
    "€": "M66 16C46 -10 12 0 12 50C12 100 46 110 66 84M0 38H46M0 60H42", "#": "M22 0L12 100M52 0L42 100M2 32H64M0 68H62", "(": "M20 -8C-4 20 -4 80 20 108", ")": "M0 -8C24 20 24 80 0 108",
    "'": "M2 0V20", '"': "M2 0V20M18 0V20", "<": "M46 24L0 54L46 84", ">": "M0 24L46 54L0 84", "×": "M0 32L44 76M44 32L0 76", "*": "M22 2V46M2 13L42 36M42 13L2 36", "@": "M58 34C40 10 14 30 20 58C26 80 56 72 58 34C56 90 84 70 82 44C78 -16 -4 -10 0 54C4 110 56 112 74 90",
}
_ACCENTS = {"\u0301": "M-4 -16L12 -36", "\u0303": "M-20 -18C-10 -36 6 -8 18 -28", "\u0308": "M-12 -24L-11 -27M12 -24L13 -27", "\u0300": "M10 -16L-6 -36"}
SPACE, GAP = 44.0, 24.0


def _signs(text: str) -> list[tuple[str, str, float]]:
    """(sign, its path, its width)."""
    out = []
    for ch in text.upper():
        if ch.isspace():
            out.append((" ", "", SPACE))
            continue
        base, *marks = ch if ch in GLYPHS else unicodedata.normalize("NFD", ch)
        if base not in GLYPHS or any(m not in _ACCENTS for m in marks):
            raise ValueError(f"the pencil cannot write {ch!r}: it has letters, accents, figures and {''.join(k for k in GLYPHS if not k.isalnum())}")
        d = GLYPHS[base]
        x0, _, x1, _ = bounds(d)
        out.append((ch, d + "".join(place(_ACCENTS[m], (x0 + x1) / 2) for m in marks), x1))
    return out


def width(text: str, size: float) -> float:
    """Px that a line takes; size is the height of its capitals."""
    signs = _signs(text)
    return (sum(w for *_, w in signs) + GAP * max(0, len(signs) - 1)) * size / 100


def strokes(text: str, x: float = 0.0, y: float = 0.0, size: float = 160, align: str = "middle", seed: int = 1, loose: float = 1.0) -> str:
    """One line of writing as path data; y is its middle and `size` the height of its capitals. loose: how uneven the hand is, 0 to 2."""
    if not text.strip():
        raise ValueError("there is nothing to write")
    r, k = random.Random(seed), size / 100
    at, out = x - {"start": 0.0, "middle": 0.5, "end": 1.0}[align] * width(text, size), []
    for _, d, w in _signs(text):
        if d:
            out.append(place(d, at, y - size / 2 + r.uniform(-3, 3) * loose * k, r.uniform(-2.2, 2.2) * loose, k * (1 + r.uniform(-0.04, 0.04) * loose)))
        at += (w + GAP) * k
    return "".join(out)
