"""Letters for the signs of a `Place`, as flat polygons in metres: Latin, kana and the 2965 most common kanji (signs.json, made by docs/data/signs.py)."""

from __future__ import annotations

import json
from collections.abc import Sequence
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from vectorframes.places import Face, Place


@lru_cache(maxsize=1)
def letters() -> dict[str, list]:
    return json.loads((Path(__file__).parent / "signs.json").read_text(encoding="utf-8"))["letters"]


def write(self: Place, text: str, x: float, y: float, z: float, size: float, color: str, *, down: bool = False, align: str = "center", wide: float | None = None) -> list[Face]:
    """Marks with a text that faces the viewer: `marks=[*p.write("寿司", x, y, z, .3, "#fbf0d8")]`. (x, y): the middle of its base, or of its top with `down=True`, which writes from top to bottom.
    size: height of a letter in metres. wide: it shrinks to this width (or height, going down). Only true words: they are read."""
    table = letters()
    if missing := [c for c in text if c not in table and c != " "]:
        raise ValueError(f"no letter {missing[0]!r} for signs: use another word, or add it to MORE in docs/data/signs.py and run it")
    k = size / 100
    steps = [40 if c == " " else 104 if down else table[c][0] + 3 for c in text]
    if wide is not None and sum(steps) * k > wide:
        k = wide / sum(steps)
    at = {"center": -sum(steps) / 2, "left": 0.0, "right": -sum(steps)}[align] if not down else 0.0
    out: list[Face] = []
    for c, step in zip(text, steps, strict=True):
        if c != " ":
            width, *polys = table[c]
            dx, dy = (-width / 2, -at - 92) if down else (at, 0)
            if down and c in "ー・-":                                          # it turns with the text
                polys = [[v for i in range(0, len(p), 2) for v in (width / 2 + (p[i + 1] - 37), 37 - (p[i] - width / 2))] for p in polys]
            out += [([(x + (dx + p[i]) * k, y + (dy + p[i + 1]) * k, z) for i in range(0, len(p), 2)], color) for p in polys]
        at += step
    return out


def on_side(self: Place, faces: Sequence[Face], x: float, z: float = 0.0, mirror: bool = False) -> list[Face]:
    """The same drawing on a wall that goes away from the viewer, at `x`: what went to the right goes away. mirror=True for a wall on the right, so that a text is read well from inside the street."""
    return [([(x, b, z + (-a if mirror else a)) for a, b, _ in p], c) for p, c in faces]
