"""Ready-made places, each one in the five moments of the day: `scenery("console-shop", "night")`. Every new place goes here, with its five moments looked at (skill vf-places)."""

from __future__ import annotations

import unicodedata
from collections.abc import Callable

from vectorframes.places import Light, Place
from vectorframes.scenery.city import old_street, shibuya, tokyo_street
from vectorframes.scenery.console_shop import console_shop
from vectorframes.scenery.japanese_house import bathroom, bedroom, dining_room, entrance, kitchen
from vectorframes.scenery.noodle_stall import noodle_stall
from vectorframes.scenery.temple import festival, temple, temple_bridge
from vectorframes.scenery.train import moving_train, train_inside, train_station

SCENERY: dict[str, tuple[Callable[..., Place], tuple[str, ...], str]] = {          # name: how it is built, other names, what it is
    "console-shop": (console_shop, ("tienda de consolas", "tienda", "taller de consolas", "shop", "console repair shop"), "a corner shop that repairs consoles, with a flat above, a machine of drinks and plants on the pavement"),
    "dining-room": (dining_room, ("comedor japones", "comedor", "sala de tatami"), "the dining room of a Japanese house: tatami, a low table laid for tea, an alcove, open to the garden"),
    "kitchen": (kitchen, ("cocina", "cocina japonesa", "japanese kitchen"), "the kitchen of the same house: sink, cooker with its oven, fridge, and a table laid for breakfast"),
    "bedroom": (bedroom, ("dormitorio", "habitacion", "cuarto", "pieza"), "a bedroom with its bed, a desk with a computer by the window, books and pictures"),
    "bathroom": (bathroom, ("bano", "bano japones"), "a bathroom of tiles: a bath of cypress with its shower, a toilet, a basin under a mirror"),
    "entrance": (entrance, ("entrada", "entrada de la casa", "genkan", "recibidor"), "the entrance of a Japanese house: a sliding door open to the street, the step, the shoes and the umbrellas"),
    "noodle-stall": (noodle_stall, ("puesto de fideos", "puesto de fideos japoneses", "puesto de ramen", "ramen", "ramen stall", "yatai"), "a Japanese noodle stall with cloths, lanterns and stools, under a tree in blossom at the foot of the steps of a shrine"),
    "train-station": (train_station, ("estacion de trenes", "estacion de tren", "estacion", "anden", "train platform"), "the platform of a small station, with the train standing at it, its doors open"),
    "train": (train_inside, ("interior del tren", "tren estacionado", "vagon", "train inside", "parked train"), "inside a train that has stopped: doors open, the station behind the windows"),
    "moving-train": (moving_train, ("tren en movimiento", "tren en marcha", "train running"), "inside a train that runs: fields, a village and hills go by behind the windows"),
    "temple": (temple, ("templo japones", "templo", "japanese temple", "pagoda"), "a Japanese temple on its terrace, with a pagoda of five floors, lanterns of stone and a tree in blossom"),
    "temple-bridge": (temple_bridge, ("puente del templo", "puente rojo", "puente de un templo japones", "red bridge"), "a red bridge over the water that leads to the gates of a shrine, among trees in blossom"),
    "festival": (festival, ("feria japonesa", "feria", "festival japones", "matsuri", "festival fair"), "the street of a festival: stalls of food, masks and goldfish under rows of lanterns, with the shrine at the end"),
    "shibuya": (shibuya, ("cruce de shibuya", "calle de shibuya", "shibuya crossing"), "the great crossing of the city: stripes, a crowd, a round tower with its giant screen, and signs everywhere"),
    "tokyo-street": (tokyo_street, ("calle de tokio", "calle de tokyo", "tokio", "callejon de bares"), "a narrow street of bars and small shops, with its signs, wires and lanterns, and the red tower at the end"),
    "old-street": (old_street, ("calle antigua", "calle de kioto", "calle con pagoda"), "a street of old wooden houses with lanterns, that ends at a pagoda"),
}


GROUPS: dict[str, tuple[str, ...]] = {                                            # as they are listed and shown, with the name that the user reads
    "Casa japonesa": ("dining-room", "kitchen", "bedroom", "bathroom", "entrance"),
    "Tren": ("train-station", "train", "moving-train"),
    "Templo y festival": ("temple", "temple-bridge", "festival"),
    "Calles": ("shibuya", "tokyo-street", "old-street"),
    "Tiendas y puestos": ("console-shop", "noodle-stall"),
}


def listed() -> str:
    """Every place with its other name and where somebody can stand."""
    return "\n".join(f"{group}\n" + "\n".join(f"  {n} ({SCENERY[n][1][0]}): {SCENERY[n][2]}. Spots: {', '.join(scenery(n).spots)}" for n in names) for group, names in GROUPS.items())


def _plain(text: str) -> str:
    return " ".join("".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c)).replace("-", " ").replace("_", " ").split())


def scenery(name: str, light: str | Light = "morning") -> Place:
    """A ready-made place by its name in English or Spanish, at a moment: dawn, morning, noon, afternoon, night (amanecer, mañana, mediodía, tarde, noche)."""
    for key, (build, others, _) in SCENERY.items():
        if _plain(name) in map(_plain, (key, *others)):
            return build(light)
    raise ValueError(f"no place {name!r}: there are {', '.join(SCENERY)}. To make another, read the skill vf-places")


__all__ = ["GROUPS", "SCENERY", "listed", "scenery"]
