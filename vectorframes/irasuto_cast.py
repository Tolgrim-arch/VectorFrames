"""Characters with a name, to use again: always the same head, body, hair, clothes and colours, in any video.

    boss = saved("jefe", x=540, y=1500, size=1.5).pose("point").feel("furious", at=2)
    makima = saved("Makima", x=540, y=1500, size=1.6).feel("sly").pose("think")

ROLES are the people that stories ask for (the boss, the strongman, the baby...), by their English or Spanish name (ALIASES). SAVED are characters that the user keeps.
They are people of `irasuto.py`: every pose, feeling and movement works, and any argument changes one: saved("jefe", id="rival", hair="combover").
A character of one series or of one video: `python -m vectorframes character "<description>" --save <name>`, a file of characters/ and nothing to write here.
A new role: a row of ROLES, its names in ALIASES (and in OTHER_HALF if the word changes with the person) and a line in the skill vf-characters.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from vectorframes import skills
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
    # trades
    "doctor": {"figure": "classic", "face": "oval", "eyes": "dot", "brows": "flat", "nose": "round", "marks": ("smile_lines",), "hair": "slick", "hair_color": "#3b2620", "skin": "#dc9a5f", "woman": False,
               "top": "coat", "top_color": "#ffffff", "shirt_color": "#cfe3f0", "bottom_color": "#46525c", "accent": "#4b78a8", "extras": ("tie", "stethoscope")},
    "nurse": {"figure": "curvy", "face": "round", "eyes": "smiling", "brows": "short", "nose": "button", "hair": "bun", "hair_color": "#4a2c22", "skin": "#fcc99c", "woman": True,
              "top": "scrubs", "top_color": "#6cc0b4", "bottom_color": "#6cc0b4", "shoes": "sneakers", "shoe_color": "#e8808a", "extras": ("badge",)},
    "scientist": {"figure": "slim", "face": "heart", "eyes": "round", "brows": "flat", "nose": "long", "hair": "messy", "back": "bob", "hair_color": "#a5502f", "skin": "#ffd2ab", "woman": True,
                  "top": "coat", "top_color": "#ffffff", "shirt_color": "#f6d98a", "bottom_color": "#5b6b86", "shoes": "sneakers", "shoe_color": "#5f94c4", "extras": ("glasses",)},
    "teacher": {"figure": "stout", "face": "oval", "eyes": "round", "brows": "thin", "nose": "button", "marks": ("smile_lines",), "hair": "pixie", "hair_color": "#6d4a2c", "skin": "#f3b27c", "woman": True,
                "top": "dress", "top_color": "#5f7f9a", "pattern": "dots", "accent": "#e9a23c", "extras": ("glasses", "necklace"), "colors": {"glasses": "#7a3b34"}},
    "police": {"figure": "sturdy", "face": "square", "eyes": "bead", "brows": "thick", "nose": "button", "mood": "serious", "hair": "neat", "hair_color": "#231a1d", "skin": "#fcc99c", "woman": False,
               "top": "uniform", "top_color": "#5f86b3", "bottom_color": "#34465e", "accent": "#2b3547", "shoes": "boots", "shoe_color": "#2c2a30", "extras": ("police_cap", "tie")},
    "firefighter": {"figure": "muscular", "face": "classic", "eyes": "tall", "brows": "thick", "nose": "dot", "hair": "short", "hair_color": "#6d4a2c", "skin": "#f3b27c", "woman": False,
                    "top": "jacket", "top_color": "#4a4650", "shirt_color": "#d9443a", "bottom_color": "#4a4650", "shoes": "boots", "shoe_color": "#f0b93a", "extras": ("fire_helmet", "vest"), "colors": {"vest": "#c99a4b"}},
    "builder": {"figure": "heavy", "face": "round", "eyes": "smiling", "brows": "bushy", "nose": "big", "marks": ("stubble",), "hair": "short", "hair_color": "#3b2620", "skin": "#dc9a5f", "woman": False,
                "top": "tee", "top_color": "#6b7f95", "bottom_color": "#5f6f86", "shoes": "boots", "shoe_color": "#a9713c", "extras": ("hard_hat", "vest")},
    "chef": {"figure": "stout", "face": "round", "eyes": "dot", "brows": "thick", "nose": "round", "hair": "curly", "back": "none", "hair_color": "#231a1d", "skin": "#ffd2ab", "woman": False,
             "top": "chef", "top_color": "#ffffff", "pattern": "none", "bottom_color": "#4a4650", "extras": ("chef_hat", "moustache", "scarf"), "accent": "#d9443a"},
    "judge": {"figure": "bony", "face": "slim", "eyes": "narrow", "brows": "arched", "nose": "long", "marks": ("smile_lines", "bags"), "mood": "serious", "hair": "perm", "hair_color": "#b9b7b5", "skin": "#ffd2ab", "woman": True,
              "top": "robe", "top_color": "#3a3640", "bottom_color": "#3a3640"},
    "graduate": {"figure": "slim", "face": "oval", "eyes": "tall", "brows": "thin", "nose": "button", "mood": "happy", "hair": "wavy", "hair_color": "#3b2620", "skin": "#b8743f", "woman": True,
                 "top": "robe", "top_color": "#3f5f9a", "bottom_color": "#3a3640", "extras": ("grad_cap",), "colors": {"grad_cap": "#35507f"}},
    # screens and news
    "journalist": {"figure": "feminine", "face": "slim", "eyes": "almond", "brows": "flat", "nose": "dot", "hair": "peekaboo", "hair_color": "#d9a14a", "skin": "#ffd2ab", "woman": True,
                   "top": "suit", "top_color": "#3f8f86", "bottom": "trousers", "bottom_color": "#3a3640", "extras": ("earrings", "badge"), "colors": {"badge": "#d9443a"}},
    "streamer": {"figure": "slim", "face": "heart", "eyes": "iris", "eye_color": "#7a5cc0", "brows": "short", "nose": "button", "mood": "happy", "hair": "odango", "hair_color": "#f08bb4", "skin": "#ffd2ab", "woman": True,
                 "top": "hoodie", "top_color": "#8d78d0", "emblem": "bolt", "bottom": "shorts", "bottom_color": "#3a3640", "shoes": "sneakers", "shoe_color": "#8d78d0", "extras": ("headset",), "colors": {"headset": "#f0679a", "emblem": "#ffe08a"}},
    "hacker": {"figure": "bony", "face": "gaunt", "eyes": "narrow", "brows": "flat", "nose": "long", "marks": ("bags",), "mood": "sly", "hair": "messy", "hair_color": "#231a1d", "skin": "#ffdcbc", "woman": False,
               "top": "hoodie", "top_color": "#474c58", "emblem": "code", "bottom_color": "#33363f", "shoes": "sneakers", "shoe_color": "#5fae7a", "extras": ("hood",), "colors": {"emblem": "#7fd89a"}},
    "developer": {"figure": "stout", "face": "round", "eyes": "round", "brows": "thick", "nose": "round", "marks": ("stubble",), "hair": "curtains", "hair_color": "#6d4a2c", "skin": "#fcc99c", "woman": False,
                  "top": "tee", "top_color": "#4a5670", "emblem": "code", "shoes": "sneakers", "shoe_color": "#e0664f", "extras": ("glasses", "beard")},
    "unknown": {"figure": "classic", "face": "classic", "hair": "short", "hair_color": "#4a4a4a", "skin": "#d8b9a0", "woman": False, "top": "hoodie", "top_color": "#7d8794", "bottom_color": "#565c66", "unknown": True},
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
    "gamer": ("jugador", "chico cansado"), "teenager": ("adolescente", "teen"),
    "doctor": ("médico", "medic"), "nurse": ("enfermera",), "scientist": ("científica", "investigadora", "química"), "teacher": ("profesora", "maestra", "docente"), "police": ("policía", "police officer", "agente", "cop"),
    "firefighter": ("bombero",), "builder": ("obrero", "albañil", "constructor", "construction worker", "ingeniero de obra"), "chef": ("cocinero", "cook"), "judge": ("jueza", "magistrada"), "graduate": ("graduada", "estudiante universitaria", "egresada"),
    "journalist": ("periodista", "reportera", "reporter", "presentadora"), "streamer": ("creadora de contenido", "youtuber", "influencer", "tiktoker"), "hacker": ("pirata informático", "ciberdelincuente", "estafador"), "developer": ("programador", "desarrollador", "informático", "programmer", "ingeniero de software", "dev"),
    "unknown": ("desconocido", "anónimo", "alguien", "anonymous", "somebody"),
    "mother": ("madre", "mamá", "mum", "mom"), "father": ("padre", "papá", "dad"), "pregnant": ("embarazada", "pregnant woman"), "grandmother": ("abuela", "anciana", "grandma"), "grandfather": ("abuelo", "anciano", "grandpa"),
    "girl": ("niña",), "boy": ("niño",), "toddler": ("niña pequeña", "bebé que camina"), "baby": ("bebé",),
}

# the same trade for a man or a woman: the clothes stay and the person is another
OTHER_HALF: dict[str, tuple[str, bool]] = {
    "doctora": ("doctor", True), "médica": ("doctor", True), "enfermero": ("nurse", False), "científico": ("scientist", False), "investigador": ("scientist", False), "profesor": ("teacher", False), "maestro": ("teacher", False), "mujer policía": ("police", True),
    "bombera": ("firefighter", True), "obrera": ("builder", True), "constructora": ("builder", True), "cocinera": ("chef", True), "juez": ("judge", False), "magistrado": ("judge", False), "graduado": ("graduate", False), "egresado": ("graduate", False), "reportero": ("journalist", False), "presentador": ("journalist", False),
    "creador de contenido": ("streamer", False), "estafadora": ("hacker", True), "programadora": ("developer", True), "desarrolladora": ("developer", True), "informática": ("developer", True), "ejecutivo": ("executive", False), "director": ("executive", False),
    "supervisora": ("manager", True), "encargada": ("manager", True), "jugadora": ("gamer", True), "trabajadora": ("employee", True), "secretario": ("office_woman", False), "musculosa": ("strongman", True), "entrenadora": ("strongman", True),
}
HOME = skills.ROOT / "characters"                                              # one file for each character that somebody has kept
CLOTHES = ("top", "top_color", "bottom", "bottom_color", "shirt_color", "shoe_color", "shoes", "accent", "extras", "colors", "pattern", "pattern_color", "emblem", "mood", "woman", "age", "unknown")


def files() -> dict[str, Path]:
    return {words(p.stem): p for p in sorted(HOME.glob("*.json"))}


def people() -> dict[str, str]:
    """Every name that a character answers to, in plain words, and its key."""
    return {words(a): k for a, (k, _) in OTHER_HALF.items()} | {words(k): k for k in (*SAVED, *ROLES)} | {words(a): k for k, others in ALIASES.items() for a in others} | {n: n for n in files()}


def recast(who: dict[str, Any], woman: bool | None = None, age: str | None = None) -> dict[str, Any]:
    """The clothes of a character on somebody else: what is of the person is left unsaid."""
    out = {k: v for k, v in who.items() if k in CLOTHES}
    if woman is not None:
        out["woman"] = woman
    if age is not None:
        out["age"] = age
    if woman:
        out["extras"] = tuple(e for e in out.get("extras", ()) if e not in ("beard", "moustache"))
    elif woman is False:
        if out.get("top") == "dress":
            out["top"] = "shirt"
        if out.get("bottom") == "skirt":
            out["bottom"] = "trousers"
        out["extras"] = tuple(e for e in out.get("extras", ()) if e not in ("necklace", "earrings", "flower"))
    return out


def row(name: str) -> dict[str, Any]:
    """What `Irasuto` takes to draw this character."""
    said, key = words(name), role(name)
    if said in files():
        return {k: tuple(v) if isinstance(v, list) else v for k, v in json.loads(files()[said].read_text(encoding="utf-8"))["who"].items()}
    who = SAVED.get(key) or ROLES[key]
    other = next((w for n, (_, w) in OTHER_HALF.items() if words(n) == said), None)
    if other is None:
        return dict(who)
    from vectorframes.irasuto_creator import whole

    return whole(recast(who, woman=other), said)


def role(name: str) -> str:
    """The key of SAVED or ROLES for what somebody calls a character, in English or Spanish, whatever its capitals and accents."""
    said = words(name)
    return people().get(said) or one_of(said.replace(" ", "_"), (*SAVED, *ROLES, *files()), "character")


def saved(name: str, id: str | None = None, **changes: Any) -> Irasuto:
    """The character called `name`: one of SAVED, of ROLES or of the folder characters/. changes: x, y, size, turn, held... and, for one scene, other clothes. id: only if it is on the screen twice."""
    key = role(name)
    who = Irasuto(id or key.replace(" ", "_"), **{**row(name), **changes})
    who.called = "" if id else name[:1].upper() + name[1:].replace("_", " ")     # as it was asked for: cast("jefe") is Jefe, though its id is "boss"
    return who


__all__ = ["ALIASES", "HOME", "OTHER_HALF", "ROLES", "SAVED", "files", "people", "recast", "role", "row", "saved"]
