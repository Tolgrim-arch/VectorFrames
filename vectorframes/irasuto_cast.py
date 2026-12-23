"""Characters with a name, that the user keeps to use again: always the same hair, clothes and colours, in any video.

    makima = saved("Makima", x=540, y=1500, size=1.6).feel("sly").pose("think")

They are people of `irasuto.py`: every pose, feeling and movement works. A new one: a row of SAVED, a row of `catalog.TOOLS` (so that a request
that names it leads here), a scene in examples/tools.py and an entry in README.md (tested).
"""

from __future__ import annotations

from typing import Any

from vectorframes.faces import one_of
from vectorframes.irasuto import Irasuto

SAVED: dict[str, dict[str, Any]] = {
    "makima": {"hair": "sidelocks", "hair_color": "#c71e25", "skin": "#ffd0ae", "woman": True, "top": "shirt", "top_color": "#e1e8ee", "extras": ("tie",), "accent": "#121013",
               "bottom": "trousers", "bottom_color": "#1b181c", "shoe_color": "#0f0d10"},
}


def saved(name: str, id: str | None = None, **changes: Any) -> Irasuto:
    """The character called `name`, whatever its capitals. changes: x, y, size, turn, held... and, for one scene, other clothes. id: only if it is on the screen twice."""
    key = one_of(name.strip().lower(), SAVED, "saved character")
    return Irasuto(id or key, **{**SAVED[key], **changes})


__all__ = ["SAVED", "saved"]
