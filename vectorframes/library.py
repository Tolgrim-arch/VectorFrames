"""Every ready piece of movement, looked up by name: `python -m vectorframes moves [group or name]`. The code is the only list; nothing is written twice."""

from __future__ import annotations

import inspect
import unicodedata
from collections.abc import Callable
from typing import Any

from vectorframes import camera3d, deform, elastic, kinetic, lyric, moves, promo, reportage, shaders, strokes, tricks

GROUPS: dict[str, tuple[str, dict[str, Callable[..., Any]]]] = {
    "entrances": ("animate(e, pop(at=1)), hidden until `at`", {f.__name__: f for f in moves.ENTRANCES}),
    "exits": ("animate(e, leave(at=3))", {f.__name__: f for f in moves.EXITS}),
    "loops": ("animate(e, headbop(bpm=112)), all the time or from `at` to `until`", {f.__name__: f for f in moves.LOOPS}),
    "accents": ("animate(e, punch(at=1)), once, and everything is as before", {f.__name__: f for f in moves.ACCENTS}),
    "shaders": ('Shader("id", [children], bloom(), chroma(6))', {n: getattr(shaders, n) for n in ("bloom", "glow", "neon", "contour", "relief", "chroma", "glitch", "water", "heat", "motion_blur", "focus", "scanlines", "film", "goo", "dissolve", "outline", "flat", "shadow", "extrude", "grade",
                                                                                                "duotone", "posterize", "vhs", "flicker", "Matte", "Blend", "Shine", "echo", "delayed", "retimed", "stepped", "zoom_blur", "vignette", "leak")}),
    "deform": ('Deform("id", [children], squash(0.4), wave(12))', {n: getattr(deform, n) for n in ("bend", "wave", "squash", "lean", "taper", "twist", "bulge", "pull", "jelly", "shock", "melt", "tremble", "tilt", "cylinder", "ball", "Puppet", "Rig")}),
    "strokes": ('mark(e, "circle", at=1), after `e` in the scene', {n: getattr(strokes, n) for n in ("mark", "arrow", "ink", "scribble", "sparkle")}),
    "tricks": ("elements of a scene", {n: getattr(tricks, n) for n in tricks.__all__}),
    "camera": ('cam = Camera3D("cam"); cam.layer(...); cam.to(...); elements=[cam.element(dur)]', {f"Camera3D.{n}": getattr(camera3d.Camera3D, n) for n in ("layer", "card", "box", "letters", "floor", "ring", "to", "whip", "shake", "handheld", "beat", "sharp")}),
    "kinetic": ("elements of a scene, or what is done to whole scenes (vf-kinetic)", {n: getattr(kinetic, n) for n in ("backdrop", "letters", "type_wall", "balloon", "odometer", "mosaic", "punch_in", "flip", "handheld", "join", "heard")}),
    "elastic": ("things and characters of rubber (vf-elastic)", {n: getattr(elastic, n) for n in ("perform", "groove", "carried", "springy", "hose", "tail", "eyes", "glove", "toon", "Shifter", "bouncy_text")}),
    "lyric": ("words that are scenery, on a song (vf-lyrics)", {n: getattr(lyric, n) for n in ("word", "flash", "split", "doodles", "hours")}),
    "promo": ("an advertisement (vf-promo)", {n: getattr(promo, n) for n in ("burger", "bites", "price", "seal", "marquee")}),
    "reportage": ("a story told with evidence, on the words of a voice (vf-reportage)", {n: getattr(reportage, n) for n in ("spoken", "pixels", "dotted", "peaks", "search", "target", "hud", "icons", "riffle", "fan", "wires", "recap", "night")}),
}
FILMS = ("kinetic", "elastic", "lyric", "promo", "reportage")                                      # whole kinds of film: each has its skill and its example, not a GIF for every piece
MOVING = ("entrances", "exits", "loops", "accents")

# how a person calls each one: "que el gato haga cabeceo y salga con desplome"
SPANISH: dict[str, dict[str, str]] = {
    "entrances": {"pop": "aparición", "slam": "impacto", "drop": "caída", "swoosh": "derrape", "spin_in": "entrada con giro", "unfold": "despliegue", "stretch_in": "encendido", "roll_in": "entrada rodando", "flip_in": "volteo", "glitch_in": "entrada con glitch", "appear": "materialización"},
    "exits": {"leave": "salida veloz", "shrink": "encogimiento", "topple": "desplome", "sucked": "succión", "vanish": "quemarse"},
    "loops": {"headbop": "cabeceo", "bounce": "rebote", "heartbeat": "latido", "wiggle": "meneo", "jitter": "stop motion", "rattle": "vibración", "breathe": "respiración", "float": "flotar", "swing": "colgar", "rock": "balanceo", "spin": "giro continuo", "orbit": "órbita",
              "sway": "vaivén al viento", "ripple": "ondulación", "scribble": "trazo vivo", "hover3d": "tarjeta flotante"},
    "accents": {"punch": "énfasis", "tada": "tachán", "rubber": "elástico", "jello": "gelatina", "nope": "negación", "hop": "salto", "hit": "golpe", "shake": "sacudida", "tug": "tirón", "whirl": "remolino", "spin3d": "vuelta de moneda", "blink": "parpadeo", "flash": "destello"},
    "shaders": {"bloom": "resplandor", "glow": "aura", "neon": "neón", "contour": "solo líneas", "flat": "silueta", "relief": "relieve", "chroma": "aberración cromática", "glitch": "interferencia", "water": "bajo el agua", "heat": "aire caliente", "motion_blur": "desenfoque de movimiento", "focus": "enfoque", "scanlines": "líneas de pantalla",
                "film": "grano de película", "goo": "gotas que se unen", "dissolve": "disolver", "outline": "borde de sticker", "shadow": "sombra", "extrude": "letras en bloque", "grade": "cambio de color", "duotone": "dos tintas", "posterize": "pocos tonos", "vhs": "cinta VHS", "flicker": "luz que falla",
                "Matte": "relleno en la forma", "Blend": "mezcla de luz", "Shine": "brillo que cruza", "echo": "estela", "delayed": "en cadena", "retimed": "otro tiempo", "stepped": "a saltos", "zoom_blur": "zoom veloz", "vignette": "viñeta", "leak": "fuga de luz"},
    "deform": {"bend": "doblar", "wave": "bandera", "squash": "estirar y aplastar", "lean": "inclinar", "taper": "perspectiva", "twist": "torcer", "bulge": "efecto lupa", "pull": "jalar", "jelly": "flan que frena", "shock": "onda de choque", "melt": "derretir", "tremble": "contorno tembloroso", "tilt": "girar en 3D",
               "cylinder": "etiqueta de lata", "ball": "pelota", "Puppet": "títere", "Rig": "huesos"},
    "strokes": {"underline": "subrayado", "double": "doble subrayado", "zigzag": "falta de ortografía", "circle": "círculo", "box": "recuadro", "cross": "equis", "strike": "tachado", "scratch": "garabato", "check": "visto bueno", "burst": "estallido", "surprise": "sorpresa", "highlight": "marcador",
                "arrow": "flecha", "ink": "pincel", "scribble": "colorear", "sparkle": "brillitos"},
    "tricks": {"Glass": "llenar el vaso", "Liquid": "llenar una forma", "bars": "persianas", "curtains": "telón", "iris": "iris", "peel": "despegar", "scratch": "raspar", "shatter": "romper", "slice": "cortar", "splash": "ola de pintura", "spotlight": "foco", "unroll": "desenrollar", "zipper": "cremallera"},
    "camera": {"layer": "parallax", "card": "carta de dos caras", "box": "caja 3D", "letters": "letras sólidas", "floor": "suelo infinito", "ring": "carrusel", "to": "vuelo de cámara", "whip": "latigazo", "shake": "temblor de cámara", "handheld": "cámara en mano", "beat": "cámara al ritmo", "sharp": "cambio de foco"},
    "kinetic": {"backdrop": "fondo vivo", "letters": "letras que llegan", "type_wall": "muro de palabras", "balloon": "letras infladas", "odometer": "cuentakilómetros", "mosaic": "mosaico", "punch_in": "salto de cámara", "flip": "cambio de fondo", "handheld": "cámara que respira", "join": "unión de escenas", "heard": "con sonido"},
    "elastic": {"perform": "viaje elástico", "groove": "bailar", "carried": "llevado", "springy": "con resorte", "hose": "brazo de goma", "tail": "cola", "eyes": "ojos", "glove": "guante", "toon": "personaje de goma", "Shifter": "forma que cambia", "bouncy_text": "letras que rebotan"},
    "lyric": {"word": "palabra deformada", "flash": "destello de impacto", "split": "mundo partido", "doodles": "garabatos vivos", "hours": "cielo que salta"},
    "promo": {"burger": "hamburguesa por capas", "bites": "mordiscos", "price": "precio que cae", "seal": "sello de oferta", "marquee": "cinta de texto"},
    "reportage": {"spoken": "texto que escribe la voz", "pixels": "armarse con píxeles", "dotted": "cifra de luces", "peaks": "curva que sube", "search": "buscador que escribe", "target": "marco que encuentra", "hud": "datos en los bordes", "icons": "papel de iconos", "riffle": "hojear páginas", "fan": "abanico de cartas",
                  "wires": "cuerdas tensas", "recap": "muro de escenas", "night": "cuarto oscuro"},
}


def spanish(group: str, name: str) -> str:
    return SPANISH[group].get(name.rpartition(".")[2].rstrip("_"), "")


def _plain(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c)).strip().replace(" ", "_").replace("-", "_").rstrip("_")


def _args(f: Callable[..., Any]) -> str:
    shown = []
    for p in inspect.signature(f).parameters.values():
        if p.name == "self" or p.kind is p.VAR_KEYWORD:
            continue
        shown.append(("*" if p.kind is p.VAR_POSITIONAL else "") + (p.name if p.default is p.empty else f"{p.name}={p.default!r}"))
    return ", ".join(shown)


def _said(f: Callable[..., Any]) -> list[str]:
    return inspect.cleandoc(f.__doc__ or "").splitlines()


def listing(group: str | None = None) -> str:
    """One line for each piece; of one group, with the arguments."""
    out = []
    for title, (use, those) in GROUPS.items():
        if group in (None, title):
            out.append(f"\n{title}: {use}")
            width = max(map(len, those))
            out += [f"  {n:<{width}}  {f'({es}) ' if (es := spanish(title, n)) else ''}{_said(f)[0]}" if group is None else f"  {n}({_args(f)})\n      {' '.join(_said(f))}" for n, f in those.items()]
    return "\n".join(out).strip()


def about(name: str) -> str:
    """A group, or everything about the pieces with that name, as the code or as a person says it in Spanish."""
    want = _plain(name)
    if want in GROUPS:
        return listing(want)
    marks = [n for n in (*strokes.MARKS, "highlight") if want in (n, _plain(SPANISH["strokes"][n]))]
    said = [f'strokes: mark(e, "{n}", at=1)\n\n' + "\n".join(_said(strokes.mark)) for n in marks]
    found = [(g, use, n, f) for g, (use, those) in GROUPS.items() for n, f in those.items() if want in (n.lower().rstrip("_"), n.lower().rpartition(".")[2], _plain(spanish(g, n)))]
    if not found and not said:
        import difflib

        names = [*GROUPS, *strokes.MARKS, *(n.rstrip("_") for _, those in GROUPS.values() for n in those), *(_plain(es) for those in SPANISH.values() for es in those.values())]
        near = difflib.get_close_matches(want, names, 3, 0.5)
        raise ValueError(f"nothing is called {name!r}" + (f": did you mean {', '.join(near)}?" if near else "") + " All the names: python -m vectorframes moves")
    return "\n\n".join(said + [f"{n}({_args(f)})\n" + "\n".join(_said(f)) + f"\nIn code: from {f.__module__} import {n.partition('.')[0]}      {use}" for _, use, n, f in found])
