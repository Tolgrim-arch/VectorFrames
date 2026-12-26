"""Characters with a name, to use again: always the same head, body, hair, clothes and colours, in any video.

    boss = saved("jefe", x=540, y=1500, size=1.5).pose("point").feel("furious", at=2)
    makima = saved("Makima", x=540, y=1500, size=1.6).feel("sly").pose("think")

ROLES are the people that stories ask for (the boss, the strongman, the baby...), by their English or Spanish name (ALIASES). SAVED are characters that the user keeps.
They are people of `irasuto.py`: every pose, feeling and movement works, and any argument changes one: saved("jefe", id="rival", hair="combover").
A new role: a row of ROLES, its names in ALIASES and a line in the skill vf-characters. A new saved character: a row of SAVED, a row of `catalog.TOOLS` (so that a request
that names it leads here), a scene in examples/tools.py and an entry in README.md. All of it is tested.
"""

from __future__ import annotations

from typing import Any

from vectorframes.faces import one_of
from vectorframes.irasuto import Irasuto
from vectorframes.styles import words

SAVED: dict[str, dict[str, Any]] = {
    "makima": {"hair": "sidelocks", "hair_color": "#c71e25", "skin": "#ffd0ae", "woman": True, "top": "shirt", "top_color": "#e1e8ee", "extras": ("tie",), "accent": "#121013",
               "bottom": "trousers", "bottom_color": "#1b181c", "shoe_color": "#0f0d10"},
}

ROLES: dict[str, dict[str, Any]] = {
    # work and money
    "boss": {"figure": "heavy", "face": "pear", "eyes": "sharp", "brows": "thick", "nose": "big", "marks": ("jowls", "shine", "bags"), "mood": "cross", "hair": "bald", "hair_color": "#4a4340", "skin": "#f6bf96", "woman": False,
             "top": "suit", "top_color": "#3d4654", "bottom_color": "#3d4654", "accent": "#b5382f"},
    "manager": {"figure": "heavy", "face": "pear", "eyes": "narrow", "brows": "bushy", "nose": "round", "marks": ("jowls",), "mood": "cross", "hair": "combover", "hair_color": "#3a2c28", "skin": "#fcc99c", "woman": False,
                "top": "shirt", "top_color": "#f3f0ea", "bottom_color": "#6b5a4a", "accent": "#7a3b34", "extras": ("suspenders", "tie")},
    "executive": {"figure": "feminine", "face": "slim", "eyes": "sharp", "brows": "arched", "nose": "long", "mood": "serious", "hair": "bun", "hair_color": "#231a1d", "skin": "#ffd2ab", "woman": True,
                  "top": "suit", "top_color": "#7a2f3d", "bottom": "skirt", "bottom_color": "#7a2f3d", "extras": ("glasses", "necklace")},
    "office_woman": {"figure": "feminine", "face": "heart", "eyes": "lashes", "brows": "arched", "hair": "medium", "hair_color": "#3b2620", "skin": "#fcc99c", "woman": True,
                     "top": "suit", "top_color": "#5b6b86", "bottom": "skirt", "bottom_color": "#5b6b86"},
    "employee": {"figure": "slim", "face": "slim", "eyes": "droopy", "brows": "short", "nose": "long", "marks": ("bags",), "hair": "neat", "hair_color": "#231a1d", "skin": "#ffd2ab", "woman": False,
                 "top": "shirt", "top_color": "#dfe9f2", "bottom_color": "#46525c", "accent": "#4b78a8", "extras": ("tie", "glasses")},
    "bodyguard": {"figure": "sturdy", "face": "square", "eyes": "narrow", "brows": "flat", "nose": "round", "marks": ("scar",), "mood": "serious", "hair": "flat_top", "hair_color": "#231a1d", "skin": "#f3b27c", "woman": False,
                  "top": "suit", "top_color": "#26343f", "bottom_color": "#26343f", "accent": "#1c1f24", "extras": ("sunglasses",)},
    # everybody
    "strongman": {"figure": "muscular", "face": "square", "eyes": "dot", "brows": "thick", "nose": "round", "hair": "buzz", "hair_color": "#3b2620", "skin": "#dc9a5f", "woman": False,
                  "top": "tank", "top_color": "#e0564e", "bottom": "shorts", "bottom_color": "#3c4658"},
    "cool_girl": {"figure": "feminine", "face": "heart", "eyes": "iris", "eye_color": "#2f8f7a", "brows": "flat", "hair": "high_ponytail", "hair_color": "#8a3b32", "skin": "#ffd2ab", "woman": True,
                  "top": "jacket", "top_color": "#2f3a44"},
    "sweet_girl": {"figure": "feminine", "face": "oval", "eyes": "round", "brows": "short", "nose": "button", "hair": "wavy", "hair_color": "#8a6238", "skin": "#ffd2ab", "woman": True,
                   "top": "dress", "top_color": "#a78bc4", "extras": ("flower",)},
    "curvy_woman": {"figure": "curvy", "face": "round", "eyes": "droopy", "brows": "arched", "nose": "round", "hair": "curly", "hair_color": "#3b2620", "skin": "#b8743f", "woman": True,
                    "top": "dress", "top_color": "#7fb77e", "extras": ("necklace",)},
    "gamer": {"figure": "slim", "face": "gaunt", "eyes": "sleepy", "brows": "flat", "marks": ("bags",), "hair": "messy", "hair_color": "#3b2620", "skin": "#ffd2ab", "woman": False,
              "top": "hoodie", "top_color": "#5a8f7b", "extras": ("headphones",)},
    "teenager": {"age": "teen", "eyes": "tall", "marks": ("freckles",), "hair": "spiky", "hair_color": "#6d4a2c", "skin": "#fcc99c", "woman": False, "top": "hoodie", "top_color": "#f0b95a"},
    # the family
    "mother": {"figure": "feminine", "face": "oval", "eyes": "lashes", "brows": "short", "hair": "side_braid", "hair_color": "#4a342c", "skin": "#ffd2ab", "woman": True, "top": "sweater", "top_color": "#e8a08a", "bottom_color": "#5f7f9a"},
    "father": {"figure": "sturdy", "face": "square", "eyes": "dot", "brows": "thick", "nose": "round", "hair": "neat", "hair_color": "#4a342c", "skin": "#fcc99c", "woman": False, "top": "polo", "top_color": "#6fa8d6", "bottom_color": "#6b5a4a", "extras": ("beard",)},
    "pregnant": {"figure": "pregnant", "face": "oval", "eyes": "lashes", "brows": "arched", "hair": "half_up", "hair_color": "#231a1d", "skin": "#f3b27c", "woman": True, "top": "dress", "top_color": "#f0b95a"},
    "grandmother": {"age": "elder", "hair": "bun", "skin": "#ffd2ab", "woman": True, "top": "sweater", "top_color": "#a78bc4", "bottom_color": "#6b5a6a", "accent": "#f3e4c8", "extras": ("apron",)},
    "grandfather": {"age": "elder", "hair": "bald", "skin": "#fcc99c", "woman": False, "top": "jacket", "top_color": "#8a9a72", "extras": ("glasses", "moustache")},
    "girl": {"age": "child", "eyes": "lashes", "hair": "twintails", "hair_color": "#4a2c22", "skin": "#fcc99c", "woman": True, "top": "dress", "top_color": "#f3a0b4"},
    "boy": {"age": "child", "eyes": "tall", "marks": ("freckles",), "hair": "messy", "hair_color": "#6d4a2c", "skin": "#ffd2ab", "woman": False, "top": "tee", "top_color": "#6fa8d6", "bottom": "shorts"},
    "toddler": {"age": "toddler", "hair": "pigtails", "hair_color": "#3b2620", "skin": "#f3b27c", "woman": True, "top": "onesie", "top_color": "#f0b95a"},
    "baby": {"age": "baby", "skin": "#ffd2ab", "hair_color": "#4a342c", "top_color": "#9fd0e6", "on_floor": True},
}

# other names that a request uses; accents and capitals do not matter
ALIASES: dict[str, tuple[str, ...]] = {
    "boss": ("jefe", "jefe gordo", "jefe calvo", "patrón", "ceo", "angry boss"), "manager": ("gerente", "encargado", "supervisor"), "executive": ("jefa", "ejecutiva", "directora", "gerenta"),
    "office_woman": ("oficinista", "empleada", "secretaria"), "employee": ("empleado", "trabajador", "salaryman", "worker"), "bodyguard": ("guardaespaldas", "matón", "mafioso", "yakuza"),
    "strongman": ("musculoso", "forzudo", "culturista", "entrenador", "muscular"), "cool_girl": ("chica", "chica cool", "chica moderna"), "sweet_girl": ("chica dulce", "novia"), "curvy_woman": ("mujer curvy", "mujer con curvas", "señora"),
    "gamer": ("jugador", "programador", "chico cansado"), "teenager": ("adolescente", "teen"),
    "mother": ("madre", "mamá", "mum", "mom"), "father": ("padre", "papá", "dad"), "pregnant": ("embarazada", "pregnant woman"), "grandmother": ("abuela", "anciana", "grandma"), "grandfather": ("abuelo", "anciano", "grandpa"),
    "girl": ("niña",), "boy": ("niño",), "toddler": ("niña pequeña", "bebé que camina"), "baby": ("bebé",),
}


def role(name: str) -> str:
    """The key of SAVED or ROLES for what somebody calls a character, in English or Spanish, whatever its capitals and accents."""
    said = words(name)
    names = {words(k): k for k in (*SAVED, *ROLES)} | {words(a): k for k, others in ALIASES.items() for a in others}
    return names.get(said) or one_of(said.replace(" ", "_"), (*SAVED, *ROLES), "character")


def saved(name: str, id: str | None = None, **changes: Any) -> Irasuto:
    """The character called `name`: one of SAVED or of ROLES. changes: x, y, size, turn, held... and, for one scene, other clothes. id: only if it is on the screen twice."""
    key = role(name)
    who = Irasuto(id or key, **{**(SAVED.get(key) or ROLES[key]), **changes})
    who.called = "" if id else name[:1].upper() + name[1:].replace("_", " ")     # as it was asked for: cast("jefe") is Jefe, though its id is "boss"
    return who


__all__ = ["ALIASES", "ROLES", "SAVED", "role", "saved"]
