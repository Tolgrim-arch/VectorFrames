"""Ready-made places, each one in the five moments of the day: `scenery("console-shop", "night")`. Every new place goes here, with its five moments looked at (skill vf-places)."""

from __future__ import annotations

import unicodedata
from collections.abc import Callable

from vectorframes.places import Light, Place
from vectorframes.scenery.console_shop import console_shop
from vectorframes.scenery.noodle_stall import noodle_stall

SCENERY: dict[str, tuple[Callable[..., Place], tuple[str, ...], str]] = {          # name: how it is built, other names, what it is
    "console-shop": (console_shop, ("tienda de consolas", "tienda", "taller de consolas", "shop", "console repair shop"), "a corner shop that repairs consoles, with a flat above, a machine of drinks and plants on the pavement"),
    "noodle-stall": (noodle_stall, ("puesto de fideos", "puesto de fideos japoneses", "puesto de ramen", "ramen", "ramen stall", "yatai"), "a Japanese noodle stall with cloths, lanterns and stools, under a tree in blossom at the foot of the steps of a shrine"),
}


def _plain(text: str) -> str:
    return " ".join("".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c)).replace("-", " ").replace("_", " ").split())


def scenery(name: str, light: str | Light = "morning") -> Place:
    """A ready-made place by its name in English or Spanish, at a moment: dawn, morning, noon, afternoon, night (amanecer, mañana, mediodía, tarde, noche)."""
    for key, (build, others, _) in SCENERY.items():
        if _plain(name) in map(_plain, (key, *others)):
            return build(light)
    raise ValueError(f"no place {name!r}: there are {', '.join(SCENERY)}. To make another, read the skill vf-places")


__all__ = ["SCENERY", "scenery"]
