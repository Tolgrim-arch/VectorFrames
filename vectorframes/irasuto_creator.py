"""A character of vector-irasutoya from a sentence: who they are, what they look like, a sheet to judge them, and a file so that they return in any video.

    who = describe("una doctora mayor, seria, con el pelo corto rosa y gafas")     # who.spec: what `Irasuto` takes; who.unknown: the words that nothing here understands
    keep("Vera", who.spec)                                                         # characters/vera.json, and then cast("Vera", 540) in any project

The command is `python -m vectorframes character "..."`. Spanish and English, whole words, no model and no network: a word is a row of a table below. What a sentence does not
say is chosen from the sentence itself, so the same words give the same person, and `take` gives others that fit them too.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from vectorframes import colour
from vectorframes.faces import rng_of
from vectorframes.irasuto import HAIR_COLORS3, SKINS3, Irasuto
from vectorframes.irasuto_cast import CLOTHES, HOME, ROLES, people, recast, role, row
from vectorframes.irasuto_figures import AGES, FOR_KIDS, SOME
from vectorframes.styles import words

Put = dict[str, Any]


def _table(rows: dict[str, Put]) -> dict[str, Put]:
    """"a, b, c" -> one row for each."""
    return {words(n): put for names, put in rows.items() for n in names.split(",")}


COLOURS = {words(n): c for names, c in {
    "rojo, roja, red": "#d9443a", "granate, burdeos, vino, maroon": "#7a2f3d", "rosa, rosado, rosada, pink": "#f08bb4", "naranja, orange": "#f08a3c", "amarillo, amarilla, yellow": "#f2c544", "dorado, dorada, gold, golden": "#e0a93a",
    "verde, green": "#6fae6e", "turquesa, teal, turquoise": "#4fb3a8", "celeste, light blue": "#8cc6ea", "azul, blue": "#4f86c6", "azul marino, navy": "#34465e", "morado, morada, violeta, lila, purple, violet": "#8d6fc4",
    "marron, cafe, brown": "#8a5a3a", "beige, crema, cream": "#ead9b8", "blanco, blanca, white": "#ffffff", "gris, grey, gray": "#9a9a9e", "negro, negra, black": "#2f2c33",
}.items() for n in names.split(",")}
HAIR_COLOURS = _table({
    "rubio, rubia, blonde, blond": {"hair_color": "#dca850"}, "pelirrojo, pelirroja, redhead, ginger": {"hair_color": "#b5502c"}, "moreno, morena, brunette": {"hair_color": "#3b2620"}, "castano, castana": {"hair_color": "#6d4a2c"}, "canoso, canosa, canas, grey haired": {"hair_color": "#b9b7b5"}})
PEOPLE = _table({
    "desconocido, anonimo, sin rostro, sin cara, misterioso, unknown, anonymous, faceless, mysterious": {"unknown": True}, "desconocida, anonima, misteriosa": {"unknown": True, "woman": True},
    "ojos juntos, close set eyes": {"exaggerate": {"gap": 0.84}}, "ojos separados, wide set eyes": {"exaggerate": {"gap": 1.14}}, "ojos enormes, huge eyes": {"exaggerate": {"eyes": 1.4}}, "nariz enorme, huge nose": {"nose": "big", "exaggerate": {"nose": 1.35}}, "boca grande, big mouth, wide smile": {"exaggerate": {"mouth": 1.5}},
    "frente grande, frenton, frentona, big forehead": {"exaggerate": {"forehead": 1.3}}, "menton grande, menton prominente, big chin": {"exaggerate": {"chin": 1.3, "long": 1.08}}, "mandibula ancha, mandibula marcada, strong jaw, wide jaw": {"face": "square", "exaggerate": {"jaw": 1.12}}, "cachetes, cachetón, cachetona, mofletes, chubby cheeks": {"exaggerate": {"cheeks": 1.14, "jaw": 1.1}}, "cara larga, long head": {"face": "slim", "exaggerate": {"long": 1.1}},
    "mujer, senora, woman, female, femenina": {"woman": True}, "hombre, senor, man, male, masculino": {"woman": False},
    "mayor, anciano, anciana, viejo, vieja, old, elderly, tercera edad": {"age": "elder"}, "joven, young": {"age": "adult"}, "adolescente, teen, teenage": {"age": "teen"}, "nino, infantil, child, kid": {"age": "child"}, "nina": {"age": "child", "woman": True}, "bebe, baby": {"age": "baby"},
    "gordo, gorda, obeso, obesa, corpulento, corpulenta, fat, heavy": {"figure": "heavy"}, "rellenito, rellenita, bajito, bajita, chubby, short person": {"figure": "stout"}, "delgado, delgada, slim": {"figure": "slim"}, "flaco, flaca, huesudo, skinny, thin": {"figure": "bony"},
    "musculoso, musculosa, fuerte, atletico, atletica, muscular, strong": {"figure": "muscular"}, "robusto, robusta, fornido, grandote, sturdy, burly": {"figure": "sturdy"}, "curvy, con curvas": {"figure": "curvy"}, "embarazada, pregnant": {"figure": "pregnant", "woman": True},
    "cara redonda, round face": {"face": "round"}, "cara cuadrada, mandibula, square face": {"face": "square"}, "cara alargada, long face": {"face": "slim"}, "cara de corazon, heart face": {"face": "heart"}, "demacrado, demacrada, gaunt": {"face": "gaunt"}, "papada, jowls": {"face": "pear", "marks": ("jowls",)},
    "serio, seria, serious": {"mood": "serious"}, "alegre, feliz, sonriente, simpatico, simpatica, amable, happy, cheerful, friendly": {"mood": "happy"}, "enojado, enojada, enfadado, enfadada, grunon, grunona, malhumorado, malhumorada, angry, grumpy": {"mood": "cross", "eyes": "sharp", "brows": "thick"},
    "triste, sad": {"mood": "sad", "eyes": "droopy"}, "malvado, malvada, villano, villana, astuto, astuta, sly, evil, villain": {"mood": "sly", "eyes": "sharp", "brows": "arched"}, "cansado, cansada, agotado, agotada, ojeroso, ojerosa, tired": {"eyes": "sleepy", "marks": ("bags",)}, "tierno, tierna, dulce, sweet, cute": {"eyes": "round", "brows": "short"},
    "cejas gruesas, cejas pobladas, cejon, cejona, thick brows, bushy brows": {"brows": "bushy"}, "nariz grande, narigon, narigona, big nose": {"nose": "big"}, "nariz larga, long nose": {"nose": "long"}, "nariz redonda, round nose": {"nose": "round"},
    "arrugas, wrinkles": {"marks": ("wrinkles",)}, "pecas, pecoso, pecosa, freckles": {"marks": ("freckles",)}, "lunar, mole": {"marks": ("mole",)}, "cicatriz, scar": {"marks": ("scar",)}, "ojeras, bags": {"marks": ("bags",)}, "barba de tres dias, barba corta, barba de pocos dias, sin afeitar, short beard, stubble, unshaven": {"marks": ("stubble",)},
    "piel clara, palido, palida, pale, fair skin": {"skin": "#ffdcbc"}, "piel bronceada, bronceado, bronceada, tan, tanned": {"skin": "#f3b27c"}, "piel morena, trigueno, triguena, brown skin": {"skin": "#dc9a5f"}, "piel oscura, piel negra, afro, dark skin, black skin": {"skin": "#a5683a"},
})
EYES_SAID = _table({"ojos, eyes": {}, "ojos grandes, big eyes": {"eyes": "round"}, "ojos pequenos, small eyes": {"eyes": "bead"}, "ojos rasgados, almond eyes": {"eyes": "almond"}, "ojos caidos, droopy eyes": {"eyes": "droopy"}, "pestanas, lashes": {"eyes": "lashes"}})
HAIR = _table({
    "calvo, calva, pelado, bald": {"hair": "bald"}, "rapado, rapada, buzz cut": {"hair": "buzz"}, "calvicie, entradas, receding": {"hair": "receding"}, "engominado, engominada, slicked": {"hair": "slick"},
    "pelo corto, cabello corto, short hair": {"hair": "short"}, "pelo largo, cabello largo, melena, long hair": {"hair": "long"}, "media melena, pelo medio, medium hair": {"hair": "medium"}, "pelo rizado, rizado, rizada, rizos, crespo, crespa, curly": {"hair": "curly"}, "pelo afro, afro hair": {"hair": "afro"},
    "pelo ondulado, ondulado, wavy": {"hair": "wavy"}, "pelo de punta, puntiagudo, spiky": {"hair": "spiky"}, "despeinado, despeinada, desordenado, messy": {"hair": "messy"}, "bob": {"hair": "bob"}, "flequillo, chasquilla, bangs": {"fringe": "straight"}, "raya al lado, side part": {"fringe": "side"},
    "mono, rodete, tomate, bun": {"hair": "bun"}, "moños, monos, odango, space buns": {"hair": "odango"}, "coleta, cola de caballo, ponytail": {"hair": "ponytail"}, "coletas, dos coletas, twintails, pigtails": {"hair": "twintails"}, "trenza, braid": {"hair": "side_braid"}, "trenzas, braids": {"hair": "braids"},
    "tupe, quiff": {"hair": "quiff"}, "cresta, mohicano, mohawk": {"hair": "mohawk"}, "mullet": {"hair": "mullet"}, "pixie": {"hair": "pixie"}, "permanente, perm": {"hair": "perm"}, "pelo, cabello, hair, haired": {},
})
TOPS = _table({
    "sueter, sweater, jersey, chaleco de lana": {"top": "sweater"}, "camiseta, polera, playera, remera, tee, t shirt": {"top": "tee"}, "polo": {"top": "polo"}, "camisa, blusa, shirt, blouse": {"top": "shirt"}, "traje, suit": {"top": "suit"}, "chaqueta, campera, chamarra, jacket": {"top": "jacket"},
    "sudadera, poleron, buzo, hoodie": {"top": "hoodie"}, "abrigo, gabardina, coat": {"top": "coat"}, "bata, bata blanca, lab coat": {"top": "coat", "top_color": "#ffffff"}, "vestido, dress": {"top": "dress"}, "sin mangas, musculosa deportiva, tank top": {"top": "tank"}, "sin camisa, sin camiseta, shirtless": {"top": "none"},
    "pijama quirurgico, ropa quirurgica, scrubs": {"top": "scrubs"}, "uniforme, uniform": {"top": "uniform"}, "chaquetilla, filipina, chef jacket": {"top": "chef"}, "toga, tunica, robe, gown": {"top": "robe"},
})
BOTTOMS = _table({"pantalon, pantalones, jeans, trousers, pants": {"bottom": "trousers"}, "pantalon corto, pantalones cortos, shorts": {"bottom": "shorts"}, "falda, pollera, skirt": {"bottom": "skirt"}})
SHOES = _table({"zapatillas, tenis, deportivas, sneakers, trainers": {"shoes": "sneakers"}, "botas, boots": {"shoes": "boots"}, "zapatos, shoes": {"shoes": "plain"}})
PATTERNS = _table({"a rayas, de rayas, rayas, rayada, rayado, striped, stripes": {"pattern": "stripes"}, "raya diplomatica, pinstripe, pinstripes": {"pattern": "pinstripes"}, "de lunares, a lunares, lunares, puntos, polka dots, dots": {"pattern": "dots"}, "a cuadros, de cuadros, cuadros, escocesa, plaid, checked, checks": {"pattern": "checks"}, "de estrellas, con estrellas, stars": {"pattern": "stars"}})
EMBLEMS = _table({"con una estrella, con estrella, logo de estrella, star logo": {"emblem": "star"}, "con un corazon, con corazon, logo de corazon, heart logo": {"emblem": "heart"}, "con un rayo, con rayo, logo de rayo, bolt logo": {"emblem": "bolt"}, "con codigo, logo de codigo, code logo": {"emblem": "code"}})
EXTRAS = {words(n): e for names, e in {
    "gafas, anteojos, lentes, glasses": "glasses", "gafas de sol, lentes de sol, sunglasses": "sunglasses", "bigote, mostacho, moustache, mustache": "moustache", "barba, barbudo, beard, bearded": "beard", "perilla, chiva, goatee": "goatee", "gorra, cap": "cap", "gorro, gorro de lana, beanie": "beanie",
    "audifonos, auriculares, cascos, headphones": "headphones", "microfono de diadema, auriculares con microfono, headset": "headset", "lazo, cinta, bow": "bow", "aretes, pendientes, aros, earrings": "earrings", "bufanda, scarf": "scarf", "mochila, backpack": "backpack", "corona, crown": "crown", "corbata, tie": "tie",
    "delantal, apron": "apron", "tirantes, suspensores, suspenders": "suspenders", "collar, necklace": "necklace", "flor, flor en el pelo, flower": "flower", "diadema, vincha, hairband": "hairband", "capucha, encapuchado, encapuchada, hood, hooded": "hood", "mascarilla, barbijo, tapabocas, mask, face mask": "mask",
    "gorro de chef, gorro de cocinero, chef hat": "chef_hat", "gorra de policia, police cap": "police_cap", "casco, casco de obra, hard hat": "hard_hat", "casco de bombero, fire helmet": "fire_helmet", "birrete, graduation cap": "grad_cap", "sombrero, sombrero de paja, straw hat": "straw_hat",
    "estetoscopio, fonendoscopio, stethoscope": "stethoscope", "credencial, gafete, acreditacion, badge, id card": "badge", "chaleco, chaleco reflectante, vest, safety vest": "vest",
}.items() for n in names.split(",")}
ONE_HAT = {"cap", "beanie", "crown", "chef_hat", "police_cap", "hard_hat", "fire_helmet", "grad_cap", "straw_hat", "hood"}          # nobody wears two
FILLER = set(words("un una uno unos unas el la los las de del con y e o que es muy lleva llevando tiene viste vestido de color en su sus al a para pero personaje persona piel ropa estilo mas "
                   "the an with and of who is very wears wearing has in his her their character person skin colour color style").split())
LIGHT, DEEP = set(words("claro clara light pale").split()), set(words("oscuro oscura dark").split())
CUT = {"corto": "short", "short": "short", "largo": "long", "long": "long", "liso": "long", "straight": "long"}
WITHOUT = ("sin", "without", "no")


@dataclass
class Described:
    spec: Put
    base: str = ""                                                             # the character of the cast that it starts from
    unknown: list[str] = field(default_factory=list)
    take: int = 1

    @property
    def code(self) -> str:
        return ", ".join(f"{k}={v!r}" for k, v in self.spec.items()).replace("'", '"')


def _phrases() -> dict[str, tuple[str, Put]]:
    """What each phrase is. The name of a role goes first only if it is longer: "gorra de policía" is a cap, not a policeman."""
    out: dict[str, tuple[str, Put]] = {}
    for part, rows in (("person", PEOPLE), ("eye", EYES_SAID), ("hairdo", HAIR_COLOURS), ("hair", HAIR), ("top", TOPS), ("bottom", BOTTOMS), ("shoe", SHOES), ("pattern", PATTERNS), ("emblem", EMBLEMS)):
        out |= {n: (part, put) for n, put in rows.items()}
    out |= {n: ("extra", {"extra": e}) for n, e in EXTRAS.items()}
    return out | {n + end: ("colour", {"colour": c}) for end in ("es", "s", "") for n, c in COLOURS.items()}


def describe(text: str, take: int = 1) -> Described:
    """The person that a sentence describes. It can start from anybody of the cast ("jefe con barba") or from a saved one ("Vera con el pelo azul"). take: 2, 3... are other people who fit the same words."""
    said, names, table = words(text).split(), people(), _phrases()
    longest = max(len(n.split()) for n in (*names, *table))
    found: list[tuple[str, Put]] = []
    base, unknown, n, drop = "", [], 0, False
    while n < len(said):
        for size in range(min(longest, len(said) - n), 0, -1):
            one = " ".join(said[n:n + size])
            if not base and one in names and not "unknown" in table.get(one, ("", {}))[1] and not (one in table and any(p == "person" for p, _ in found)):          # "niña" alone is the girl of the cast
                base, n = one, n + size
                break
            if one in table:
                part, put = table[one]
                found.append((f"no {part}" if drop else part, put))
                n, drop = n + size, False
                break
        else:
            word = said[n]
            if word in WITHOUT:
                drop = True
            elif word in LIGHT | DEEP and found and found[-1][0] == "colour":
                c = found[-1][1]["colour"]
                found[-1] = ("colour", {"colour": colour.light(c, 0.4) if word in LIGHT else colour.shadow(c, 0.5)})
            elif word in CUT and any(p in ("hair", "hairdo") for p, _ in found):          # "pelo rosa y corto"
                found.append(("hair", {"hair": CUT[word]}))
            elif word not in FILLER:
                unknown.append(word)
            n += 1
    out = Described(_person(base, found, " ".join(said), take), role(base) if base else "", unknown, take)
    Irasuto("try", **out.spec)                                                 # what cannot be is said now, and not in the video
    return out


def _person(base: str, found: Sequence[tuple[str, Put]], seed: str, take: int) -> Put:
    spec: Put = dict(row(base)) if base else {}
    asked = {k: v for part, put in found if part == "person" for k, v in put.items() if k not in ("marks", "exaggerate")}
    other = {k: v for k, v in asked.items() if k in ("woman", "age") and v != spec.get(k, "adult" if k == "age" else None)}
    if base and other:                                                         # the trade stays and the person is another
        spec = recast(spec, **other)
    if asked.get("unknown"):                                                   # nothing of a person whom nobody has seen is told, but for what was said
        spec = {**recast(spec), **{k: v for k, v in ROLES["unknown"].items() if k not in CLOTHES}, "woman": False, "mood": "neutral", "extras": tuple(e for e in spec.get("extras", ()) if e not in ("beard", "moustache", "earrings", "necklace", "flower", "glasses"))}
        if asked.get("woman"):
            spec["hair"] = "bob"
    spec.update(asked)
    if more := {k: v for part, put in found if part == "person" for k, v in put.get("exaggerate", {}).items()}:
        spec["exaggerate"] = {**spec.get("exaggerate", {}), **more}
    extras, colors = list(spec.get("extras", ())), dict(spec.get("colors", {}))
    marks = [m for part, put in found if part == "person" for m in put.get("marks", ())]
    dropped = {put.get("extra") for part, put in found if part == "no extra"}
    extras = [e for e in extras if e not in dropped]
    if base and role(base) in ROLES and any(part in ("hair", "hairdo") for part, _ in found):          # a head that is told is somebody else's: the trade does not lend its beard
        extras = [e for e in extras if e not in ("beard", "moustache", "goatee")]
    last, waiting = "", ""                                                     # whose a colour is: of what was said just before ("pelo rosa"), or after it in English ("pink hair")
    paint = {"hair": "hair_color", "hairdo": "hair_color", "top": "top_color", "bottom": "bottom_color", "shoe": "shoe_color", "pattern": "pattern_color", "emblem": "", "eye": "eye_color"}

    def colour_of(part: str, c: str) -> None:
        if part == "pattern" and not any(k == "top" for k in painted):          # "polera a rayas amarilla": the cloth first, and then what is on it
            part = "top"
        painted.append(part)
        if part == "eye":
            spec["eye_color"] = c
            if spec.get("eyes") not in ("round", "bead", "almond", "droopy") or not any("eyes" in put for p, put in found if p == "eye"):
                spec["eyes"] = "iris"
        elif part in ("emblem", "extra"):
            colors["emblem" if part == "emblem" else thing] = c
        else:
            spec[paint[part]] = c

    thing, painted = "", []
    for part, put in found:
        if part == "colour":
            if last in (*paint, "extra"):
                colour_of(last, put["colour"])
                last = ""
            else:
                waiting = put["colour"]
            continue
        if part.startswith("no "):
            if part == "no hair":
                spec["hair"] = "none"
            if part == "no person" and "marks" in put:
                spec["marks"] = tuple(m for m in spec.get("marks", ()) if m not in put["marks"])
            continue
        if part == "extra":
            thing = put["extra"]
            extras = [e for e in extras if thing not in ONE_HAT or e not in ONE_HAT or e == thing]
            extras += [thing] * (thing not in extras)
            if thing == "sunglasses" and "glasses" in extras:
                extras.remove("glasses")
        elif part != "person":
            if put.get("hair") == "messy" and any(p == "hair" and "hair" in q for p, q in found[:found.index((part, put))]):          # "pelo largo despeinado": it is still long
                put = {"dome": "messy"}
            if part == "hair" and "hair" in put:
                for k in ("fringe", "back", "dome", "locks"):
                    spec.pop(k, None)
            if part == "top" and spec.get("top") != put["top"]:                # other clothes, without the details of the first
                spec.pop("pattern", None), spec.pop("emblem", None)
            spec.update(put)
        last = part
        if waiting and part != "person":
            colour_of(part, waiting)
            waiting, last = "", ""
    if spec.get("hair") == "short" and spec.get("woman") and any(put.get("hair") == "short" for _, put in found):
        spec["hair"] = "pixie"
    if waiting and "top_color" not in spec:
        spec["top_color"] = waiting
    if marks:
        spec["marks"] = tuple(dict.fromkeys((*spec.get("marks", AGES[spec.get("age", "adult")].marks), *marks)))
    if extras or "extras" in spec:
        spec["extras"] = tuple(extras)
    if colors := {k: c for k, c in colors.items() if k in (*extras, "ribbon") or k == "emblem" and spec.get("emblem")}:
        spec["colors"] = colors
    else:
        spec.pop("colors", None)
    return whole(spec, seed if take == 1 else f"{seed} {take}", again=take > 1, said={k for part, put in found if not part.startswith("no ") for k in put} | ({"eyes"} if "eye" in painted else set()) | ({"hair_color"} if "hair_color" in spec and any(p == "hairdo" or p == "hair" for p, _ in found) else set()))


WEAR = (["sweater", "tee", "shirt", "hoodie", "jacket", "polo"], ["#e8808a", "#6fa8d6", "#7fb77e", "#f0b95a", "#a78bc4", "#5d9c86", "#e0795a"])
CUTS = {"woman": ("bob", "long", "medium", "wavy", "ponytail", "bun", "high_ponytail", "side_braid", "pixie", "curly", "hime"), "man": ("short", "neat", "spiky", "quiff", "slick", "curtains", "messy", "flat_top"), "girl": ("bob", "twintails", "pigtails", "braids", "ponytail"), "boy": ("short", "messy", "spiky", "boyish")}


def whole(spec: Put, seed: str, again: bool = False, said: Iterable[str] = ()) -> Put:
    """Everything that the sentence did not say, decided: a saved character must not depend on the id it is given. again: also what the cast says, if it is of the person and not of the trade."""
    spec, pick = dict(spec), lambda what, options: rng_of(words(seed), 1, what).choice(list(options))
    if again:
        for k in ("face", "figure", "eyes", "brows", "nose", "skin", "hair_color", "marks", "hair", "fringe", "back", "dome", "locks"):
            if k not in said:
                spec.pop(k, None)
    age = spec.get("age", "adult")
    if "woman" not in spec:
        spec["woman"] = spec.get("top") == "dress" or spec.get("bottom") == "skirt" or not {"beard", "moustache"} & set(spec.get("extras", ())) and pick("woman", (True, False))
    young = age in ("baby", "toddler", "child")
    if young and spec.get("figure") not in (None, "classic", *FOR_KIDS):       # a child keeps the body of a child
        spec.pop("figure")
    some = SOME["child" if age == "child" else "elder" if age == "elder" else "woman" if spec["woman"] else "man"] if age not in ("baby", "toddler") else {}
    calm = spec.get("mood", "neutral") in ("neutral", "happy")
    for k, options in some.items():
        if k == "eyes" and not calm:                                           # a smile of the eyes is not serious
            options = [o for o in options if o != "smiling"]
        if k == "brows" and age == "elder":
            options = ("thin", "flat") if spec["woman"] else ("bushy", "flat")
        if k == "figure" and age == "elder":
            options = ("stout", "stout", "bony") if spec["woman"] else ("bony", "bony", "stout")
        spec.setdefault(k, pick(k, options))
    if age != "baby":
        spec.setdefault("hair", pick("hair", CUTS[("girl" if spec["woman"] else "boy") if age in ("child", "toddler") else "woman" if spec["woman"] else "man"]))
        spec.setdefault("top", pick("top", WEAR[0]))
    spec.setdefault("skin", pick("skin", SKINS3))
    spec.setdefault("hair_color", pick("grey", ("#c9c6c4", "#b9b7b5", "#e0dedb")) if age == "elder" else pick("hair_color", HAIR_COLORS3))
    spec.setdefault("top_color", pick("top_color", WEAR[1]))
    return spec


# ----------------------------------------------------------------------------- to keep them
def keep(name: str, spec: Put, said: str = "", home: Path | None = None) -> Path:
    """Write characters/<name>.json. Another one with that name is replaced; a name of the cast is refused."""
    slug = words(name).replace(" ", "-")
    home = home or HOME
    if not slug:
        raise ValueError("a character needs a name with letters")
    file = home / f"{slug}.json"
    if words(name) in people() and not file.is_file():
        raise ValueError(f"{name!r} is already somebody of the cast: choose another name")
    Irasuto("try", **spec)
    home.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps({"name": name, "said": said, "who": spec}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return file


# ----------------------------------------------------------------------------- to judge them
INK = "#4a4048"


def _label(id: str, text: str, x: float, y: float, size: float = 30) -> Any:
    from vectorframes.elements import Text
    from vectorframes.irasuto_props import FONT

    return Text(id, text=text, x=x, y=y, size=size, weight=800, family=FONT, fill=INK)


def _page(els: list[Any], w: float, h: float) -> Any:
    from vectorframes.svgfile import illustration

    return illustration(*els, width=int(w), height=int(h), duration=4, background="#ffffff")


def sheet(name: str, spec: Put) -> Any:
    """One person from every side, with six feelings and six gestures: what has to hold before they enter a video."""
    from vectorframes.elements import Group, Rect
    from vectorframes.irasuto_acting import apex

    w, els = 420, []
    for n, side in enumerate(("front", "right", "profile_right", "back", "left", "profile_left")):
        els += [Irasuto(f"v{n}", x=w * (n + 0.5), y=760, facing=side, **spec).element(4), _label(f"v{n}_t", side, w * (n + 0.5), 810)]
    for n, mood in enumerate(("happy", "surprised", "angry", "sad", "thinking", "laugh")):
        x, p = w * (n + 0.5), Irasuto(f"f{n}", **{**spec, "mood": "neutral", "stoop": 0, "turn": 0}).feel(mood).fit(400, 440, "waist")
        els += [Group(f"f{n}_g", x=x - 200, y=850, clip=Rect(f"f{n}_c", x=200, y=220, w=400, h=440, r=30), children=[Rect(f"f{n}_b", x=200, y=220, w=400, h=440, fill="#eef5f8"), p.element(4)]), _label(f"f{n}_t", mood, x, 1330)]
    for n, pose in enumerate(("wave", "explain", "point", "think", "cheer", "facepalm")):
        els += [Irasuto(f"g{n}", x=w * (n + 0.5), y=2130, **spec).pose(pose, at=1.5 - apex(pose)).element(4), _label(f"g{n}_t", pose, w * (n + 0.5), 2180)]
    return _page(els, 6 * w, 2210)


def beside(png: bytes, pictures: Sequence[Path], out: Path) -> Path:
    """The character next to the photographs, at the same height: what makes this person be this person, is it there?"""
    import io

    from PIL import Image

    high = 900
    ims = [Image.open(p).convert("RGB") for p in pictures] + [Image.open(io.BytesIO(png)).convert("RGB")]
    ims = [im.resize((max(1, round(im.width * high / im.height)), high), Image.Resampling.LANCZOS) for im in ims]
    page = Image.new("RGB", (sum(im.width + 20 for im in ims) + 20, high + 40), "#ffffff")
    x = 20
    for im in ims:
        page.paste(im, (x, 20))
        x += im.width + 20
    page.save(out)
    return out


def portrait(spec: Put) -> Any:
    """Head and shoulders, from the front and in three quarters: to be compared with a photograph."""
    from vectorframes.elements import Group

    els = [Group(f"b{n}_g", x=560 * n, children=[Irasuto(f"b{n}", **{**spec, "facing": side}).fit(560, 620, "bust").element(4)]) for n, side in enumerate(("front", "right"))]
    return _page(els, 1120, 620)


def _black(figure: Any) -> Any:
    """Only the outline."""
    for e in figure.iter():
        for k in ("fill", "stroke"):
            if isinstance(getattr(e, k, None), str) and getattr(e, k) != "none":
                setattr(e, k, INK)
            elif getattr(e, k, None) is not None:                              # a soft colour that fades: the cheeks
                setattr(e, k, None)
    return figure


def lineup(who: Sequence[tuple[str, Put]]) -> Any:
    """Several side by side, and under them only their outlines: two who cannot be told apart there are the same drawing."""
    w, els = 440, []
    for n, (name, spec) in enumerate(who):
        x, name = w * (n + 0.5), name if len(name) < 26 else f"{name[:24].rstrip()}…"
        els += [Irasuto(f"p{n}", x=x, y=830, **spec).element(4), _label(f"p{n}_t", name, x, 885, 32), _black(Irasuto(f"s{n}", x=x, y=1680, **{**spec, "shadow": False, "finish": None, "pattern": "none", "emblem": None, "mood": "neutral"}).element(4))]
    return _page(els, max(3, len(who)) * w, 1730)


def alike(who: Sequence[tuple[str, Put]]) -> list[str]:
    """The pairs that share too much of what is seen from far away."""
    out = []
    people_ = [(n, Irasuto("a", **s)) for n, s in who]
    for k, (a, p) in enumerate(people_):
        for b, q in people_[k + 1:]:
            if p.unknown and q.unknown:                                        # they are alike on purpose
                continue
            same = [what for what, x, y in (("the age", p.age, q.age), ("the body", p.figure_name, q.figure_name), ("the head", p.face_name, q.face_name), ("the hair", (p.dome, p.back), (q.dome, q.back)), ("the eyes", p.eyes, q.eyes), ("the clothes", (p.top, p.bottom), (q.top, q.bottom))) if x == y]
            if {"the age", "the body"} <= set(same) and len(same) >= 4:
                out.append(f"{a} and {b} share {', '.join(same)}: change the body, the head or the hair of one")
    return out


__all__ = ["Described", "alike", "beside", "describe", "keep", "lineup", "portrait", "sheet", "whole"]
