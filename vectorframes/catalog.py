"""Named tools: the pieces of VectorFrames that the user asks for by name ("usa la Mano Gigante para llevarse la palabra").

Styles decide the look of a whole video (`vectorframes.styles`); a tool is one thing inside it, and several can be combined.
A new tool: one row here, one scene in examples/tools.py and one entry in README.md (tested).

People seldom say a name. "Un bosque con niebla" and "que caiga confeti cuando gane" ask for an effect as much as "usa los Efectos Climáticos": those words are in SEEN.
In what is told ("un video sobre la niebla de Londres") the same words are only a hint, that `new` and `status` show and nobody has to follow.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from vectorframes import skills
from vectorframes.styles import USED_BY, words

_CUE = r"\b(?:usa(?:r|ndo|ndola|ndolo)?|use|using|utiliza(?:r|ndo)?|aplica(?:r|ndo)?|herramientas?|tools?|mezcl(?:a|ar|ando)|combin(?:a|ar|ando)|mix|combine)\b"
_STOP = r"\b(?:para|sobre|about|to)\b"


@dataclass(frozen=True)
class Tool:
    name: str                          # what the user says
    aliases: tuple[str, ...]
    code: str                          # what the agent imports
    what: str
    doc: tuple[str, str, str]          # skill, reference ("" = the skill itself), start of its heading ("" = the whole document)
    common: bool = False               # its name can also be the topic of a video: it needs "usa" or "herramienta" before it
    approved: str = ""                 # what the user approved, and when: its look is not changed without asking them

    @property
    def slug(self) -> str:
        return words(self.name).replace(" ", "-")


_DRAW, _KIT, _API = ("vf-illustration", "toolkit"), ("vf-video-build", "kit"), ("vf-video-build", "api")
_FX = "vf-motion-fx"
_BIG = ("vf-giant-props", "tools", "")
TOOLS = (
    Tool("Mano Gigante", ("giant hand", "gran mano", "mano grande", "bighand"), "vectorframes.bighand.BigHand",
         "a big jointed hand that takes, brings, drops, throws, taps and flicks people, words and cards", ("vf-giant-props", "hand", "")),
    Tool("Lápiz Gigante", ("giant pencil", "lapiz grande", "bigpencil", "lapiz"), "vectorframes.BigPencil", "a big pencil that writes by hand, underlines, circles, crosses out and makes a drawing appear, alone or in the Mano Gigante", _BIG),
    Tool("Goma Gigante", ("giant eraser", "borrador gigante", "goma de borrar", "bigeraser", "goma"), "vectorframes.BigEraser", "a big eraser that rubs out words and drawings and leaves crumbs, alone or in the Mano Gigante", _BIG),
    Tool("Imán Gigante", ("giant magnet", "iman grande", "bigmagnet", "iman"), "vectorframes.BigMagnet", "a big magnet that attracts, carries, drops and repels words, coins and people, alone or in the Mano Gigante", _BIG),
    Tool("Lupa Gigante", ("giant magnifying glass", "lupa grande", "biglens", "lupa"), "vectorframes.BigLens", "a big magnifying glass that enlarges what is under it and shows what was hidden, alone or in the Mano Gigante", _BIG),
    Tool("Personajes Geométricos", ("geometric characters", "personajes limpios"), "vectorframes.character.Character",
         "clean, bright people with a face: 30 expressions, 15 gestures, they look and talk", (*_DRAW, "`vectorframes.character`")),
    Tool("Siluetas Articuladas", ("jointed silhouettes", "siluetas de perfil"), "vectorframes.people.person",
         "faceless figures in profile that walk, sit, type, push or point", (*_KIT, "`vectorframes.people`")),
    Tool("Mascota Expresiva", ("expressive mascot", "actor"), "vectorframes.Actor", "any thing with a face: a blob, a logo or a box that jumps, trembles and feels", (*_API, "")),
    Tool("ShapeGuys", ("shapeguy", "shape guys", "shape guy", "con shapeguys", "los shapeguys", "with shapeguys", "the shapeguys", "figuras con personalidad", "objetos con ojos", "objetos con cara", "shapes with personality"), "vectorframes.ShapeGuy",
         "shapes and things (carrot, bag, tree, pencil, phone...) that live with only eyes, pupils and brows: 36 moods, 11 shapes of brow; they fly, hop, dance and walk on two legs", ("vf-shapeguys", "", "")),
    Tool("Makima", ("personaje makima", "personaje de makima", "con makima", "character makima", "with makima"), "vectorframes.irasuto_cast.saved",
         "a saved character of vector-irasutoya: red hair with two long locks, shirt and black tie, a smile that knows more than you", ("vf-illustration", "figures", "Makima")),
    Tool("Elenco Irasutoya", ("elenco", "elenco de personajes", "personajes irasutoya", "personajes de irasutoya", "irasutoya cast", "irasutoya characters", "jefe malhumorado", "jefe gordo", "gerente gordo", "personaje musculoso", "abuela irasutoya", "bebe irasutoya", "personaje de jefe", "personaje de abuela", "personaje de bebe", "creador de personajes", "crea un personaje", "crear un personaje", "character creator", "create a character"),
         "vectorframes.irasuto_cast.saved", "36 people of vector-irasutoya by their role (jefe, empleado, doctora, policía, streamer, hacker, jueza, mamá, abuela, bebé...), a command that makes any other from a sentence, caricatures of known people, and a blue one with a question mark for who has no known face", ("vf-characters", "", "")),
    Tool("Escenarios 3D", ("escenario 3d", "fondos 3d", "fondo 3d", "3d places", "3d scenery", "tienda de consolas", "console repair shop", "puesto de fideos", "puesto de fideos japoneses", "puesto de ramen", "noodle stall", "casa japonesa", "japanese house", "interior de tren", "train interior", "estacion de tren", "templo japones", "japanese temple", "festival japones", "calle de shibuya", "calle de tokio", "cafeteria", "tienda de conveniencia", "set de noticias", "noticiero", "laboratorio", "hospital", "quirofano", "comisaria", "estacion de policia", "habitacion gamer", "habitacion de un jugador", "escuela japonesa", "salon de clases", "sala de servidores", "oficina de un estudio", "local de ramen", "local de sushi", "tienda de ropa", "barrio tranquilo", "parque", "estacion de bomberos", "fabrica", "bosque", "fogata", "zona costera", "playa", "puerto pesquero", "desierto con cactus", "carretera del desierto"), "vectorframes.scenery.scenery, vectorframes.places.Place",
         "places in flat warm art with real sun, sky-blue shadows and lamps, at dawn, morning, noon, afternoon and night; a character stands in them and the camera walks", ("vf-places", "", "")),
    Tool("Efectos Espectaculares", ("efecto espectacular", "spectacular effects", "meteorito", "efecto de meteorito", "asteroide", "meteorite", "lluvia de meteoritos", "tsunami", "efecto de tsunami", "maremoto", "ola gigante", "giant wave", "volcan", "efecto de volcan", "volcan en erupcion", "erupcion volcanica", "volcano",
                                    "eclipse", "efecto de eclipse", "eclipse solar", "eclipse lunar", "luna roja", "luna de sangre", "gravedad cero", "efecto de gravedad cero", "sin gravedad", "ingravidez", "zero gravity"), "vectorframes.spectacle.spectacle",
         "a meteorite, a tsunami, a volcano, an eclipse and zero gravity over any lit 3D place or flat scene, for the first seconds: the light changes, things shake or float, and each one sounds", ("vf-spectacle", "", ""), approved="all five, 2026-12-25"),
    Tool("Efectos Climáticos", ("efecto climatico", "efectos de clima", "efectos del clima", "weather effects", "efecto de lluvia", "rain effect", "dia de lluvia", "lluvia animada", "efecto de tormenta", "tormenta electrica", "dia de tormenta", "thunderstorm", "lluvia y truenos", "tormenta y truenos", "efecto de tornado", "efecto de un tornado", "tornado animado", "tornado gigante",
                                "dia caluroso", "dia de calor", "efecto de calor", "heat effect", "efecto de desierto", "tormenta de arena", "sandstorm",
                                "efecto de nieve", "nieve cayendo", "escena nevada", "snow effect", "efecto de ventisca", "blizzard effect", "snowstorm", "efecto de niebla", "niebla animada", "fog effect", "petalos de cerezo", "cherry petals", "hojas de otono", "autumn leaves", "aurora boreal", "northern lights", "efecto de arcoiris", "arcoiris animado", "rainbow effect", "efecto de inundacion", "inundacion animada", "flood effect"), "vectorframes.weather.weather",
         "rain, a storm with bolts and thunder, a tornado that takes things away, a day of heat, a sandstorm, snow, a blizzard, fog, cherry petals, autumn, an aurora, a rainbow and a flood where things float, over any lit 3D place or flat scene, with their light and their sound", ("vf-weather", "", ""), approved="snow, blizzard, fog, petals, autumn, aurora, rainbow, flood and the fog of terror, 2026-12-25"),
    Tool("Energía y Magia", ("energy and magic", "efectos de energia", "efectos de magia", "efectos magicos", "magic effects", "portal", "portales", "portal magico", "portal de energia", "magic portal", "aura", "auras", "aura de poder", "aura de energia", "aura de calma", "aura oscura", "power aura",
                             "particulas brillantes", "particulas magicas", "glowing particles", "luciernagas", "lineas de velocidad", "speed lines", "hipervelocidad", "hyperspace"), "vectorframes.magic.magic, vectorframes.magic.passage",
         "portals that bring somebody, drink a word or lead to the next place, auras of power, calm and darkness, points of light, speed lines and transitions, over any lit 3D place or flat scene, with their light and their sound", ("vf-magic", "", ""), approved="all of it, 2026-12-25"),
    Tool("Efectos de Destrucción", ("efecto de destruccion", "destruction effects", "destruction effect", "efecto de explosion", "explosion animada", "explosion gigante", "explosion effect", "efecto de fuego", "fuego animado", "fire effect", "efecto de incendio", "efecto de humo", "humo animado", "smoke effect", "efecto de escombros", "efecto de derrumbe",
                                    "efecto de grietas", "grietas animadas", "efecto de terremoto", "efecto de un terremoto", "terremoto animado", "earthquake effect"), "vectorframes.destruction.Destruction",
         "an explosion, fire, smoke, debris, cracks and an earthquake, over any lit 3D place or flat scene: they light it, shake the camera, and break or burn your words, with their sound", ("vf-destruction", "", ""), approved="all six, 2026-12-25"),
    Tool("Fallos Digitales", ("fallo digital", "efectos de fallos", "glitch",  "digital failures", "efecto glitch", "efecto de glitch", "glitch effect", "mundo con glitch", "fallo grafico", "error grafico", "pantalla azul", "pantallazo azul", "blue screen", "bsod", "apagon", "corte de luz", "blackout", "power cut",
                              "efecto de chispas", "cortocircuito", "mundo en pixeles", "deshacerse en pixeles", "se deshace en pixeles", "desintegrarse en pixeles", "desintegracion en pixeles", "dissolve into pixels"), "vectorframes.faults.fault",
         "a glitch that leaves the world without textures, a blue screen in the sky, a blackout with sparks that light the street, a world that comes apart in pixels, over any lit 3D place or flat scene, with their sound", ("vf-faults", "", ""), approved="all four, 2026-12-25"),
    Tool("Efectos de Celebración", ("efecto de celebracion", "celebration effects", "efecto de confeti", "lluvia de confeti", "canon de confeti", "confeti", "confetti", "efecto de fuegos artificiales", "fuegos artificiales", "fireworks", "lluvia de monedas", "rain of coins", "coin rain", "lluvia de billetes", "lluvia de dinero", "money rain", "efecto de fiesta"), "vectorframes.celebration.celebration",
         "confetti with cannons and streamers, fireworks that light the place and write figures, a rain of coins that bounce and pile up, a rain of banknotes, a party, a price that bursts into coins, inside any lit 3D place or flat scene, with their sound", ("vf-celebration", "", ""), approved="all of it, 2026-12-25"),
    Tool("Cuerpo por Dentro", ("inside the body", "el cuerpo por dentro", "interior del cuerpo", "dentro del cuerpo", "short medico", "shorts medicos", "video medico", "videos medicos", "informacion medica", "medical short", "science in 8 bit", "science in 8bit"), "vectorframes.pulse.Body, vectorframes.pulse.Vessel, vectorframes.pulse.dive",
         "skin, vessels, blood, venom, antibodies, wounds that heal, in pixels and with faces; the camera dives into a character and comes back", ("vf-body", "", "")),
    Tool("Serpientes", ("snakes", "serpiente venenosa", "mordedura de serpiente", "snake bite", "snakebite", "vibora"), "vectorframes.irasuto_snake.Snake", "a snake of the style vector-irasutoya, in rings or on its way, that bites a point on the exact second", ("vf-body", "", "Ready"), True),
    Tool("Escenario en Perspectiva", ("perspective stage", "perspectiva"), "vectorframes.space.Space", "rooms, streets and buildings measured in metres", (*_DRAW, "`vectorframes.space`")),
    Tool("Naturaleza Viva", ("living nature", "naturaleza"), "vectorframes.nature", "trees, hills, clouds, grass and water that sway", (*_DRAW, "`vectorframes.nature`")),
    Tool("Paisaje Píxel", ("pixel landscape", "pixelscape", "paisaje pixel art"), "vectorframes.pixelscape.pixelscape", "pixel-art backgrounds with parallax: mountains, city, forest, sea, space, cave",
         (*_KIT, "`vectorframes.pixelscape`")),
    Tool("Nombres y Globos", ("names and balloons", "nombres con linea", "etiquetas con linea", "callouts", "globos de texto", "globo de texto", "globos de dialogo", "globos de comic", "globos de manga", "globos de videojuego", "speech balloons", "nombre de cada cosa"), "vectorframes.callouts.callout, balloon; v.name, v.say",
         "a white dot on a thing, a line and its name with what it does, that follow it while it moves; and balloons with what characters say", (*_KIT, "`vectorframes.callouts`")),
    Tool("Vista Isométrica", ("isometric view", "vista explotada", "exploded view", "isometrico"), "vectorframes.technical.Iso", "solids seen from above that come apart, with measures and names",
         (*_KIT, "`vectorframes.technical`")),
    Tool("Pantallas y Terminal", ("screens and terminal", "terminal animada", "pantallas"), "vectorframes.technical", "phones, windows and a terminal that types", (*_KIT, "`vectorframes.technical`")),
    Tool("Línea de Tiempo", ("linea del tiempo", "lineas de tiempo", "lineas del tiempo", "timeline", "cronologia", "cronologia animada", "chronology",
         *(f"linea de tiempo {how} {form}" for form in ("camino", "cinta", "sendero", "horizonte", "epocas") for how in ("en", "de"))), "vectorframes.Chronology",
         "dates that arrive on the word, in five forms: camino, cinta, sendero, horizonte and épocas", ("vf-timelines", "timeline", "")),
    Tool("Gráficos Animados", ("animated charts", "graficos", "charts"), "vectorframes.charts", "bars, lines, shares, gauges, networks with traffic and git histories, true to the numbers",
         (*_DRAW, "`vectorframes.charts`"), True),
    Tool("Globo Terráqueo", ("globe", "earth globe", "globo 3d", "globo del mundo", "vuelo por el globo", "giro al lugar", "globo"), "vectorframes.Globe", "the Earth as a ball that turns: flights that go around it, countries that light up, pins, and a camera that comes closer (Vuelo por el Globo, Giro al Lugar)",
         ("vf-maps", "", "")),
    Tool("Mapa Animado", ("animated map", "world map", "mapa del mundo", "mapamundi", "mapas animados", "zoom al pais", "ruta con paradas", "travesia en barco", "mapa de datos", "mapas", "mapa"), "vectorframes.WorldMap", "a map with the real countries: it flies to any place, lights up countries, draws journeys and shows data (Zoom al País, Ruta con Paradas, Travesía en Barco, Mapa de Datos)",
         ("vf-maps", "", "")),
    Tool("Movimientos Vivos", ("living movements", "ready movements", "movimientos listos", "after effects", "alight motion", "headbop", "head bop", "wiggle", "animaciones listas"), "vectorframes.animate, vectorframes.moves",
         "45 movements for anything: entrances with weight, headbop, wiggle, heartbeat, hops, blows, exits", (_FX, "living", "")),
    Tool("Cámara 3D", ("3d camera", "camera 3d", "camara tridimensional", "parallax", "tarjetas 3d", "letras 3d"), "vectorframes.Camera3D", "a camera that flies between layers, cards with two faces, boxes, solid letters and floors", (_FX, "camera", "")),
    Tool("Shaders", ("efectos de luz", "efectos de lente", "shader", "bloom", "neon", "luces de neon"), "vectorframes.Shader, vectorframes.shaders", "light, lens and surface: bloom, neon, glitch, chromatic aberration, water, dissolve, motion blur, VHS and more",
         (_FX, "shaders", ""), True),
    Tool("Deformación Elástica", ("elastic deformation", "deformacion", "deformaciones", "deformaciones elasticas", "estirar y aplastar", "squash and stretch", "rigging", "titere de pines", "puppet"), "vectorframes.Deform, Puppet, Rig",
         "drawings that squash, stretch, wave, melt and turn, with pins or bones", (_FX, "elastic", "")),
    Tool("Trazos a Mano", ("hand drawn lines", "hand drawn strokes", "lineas a mano", "trazos", "marcas a mano"), "vectorframes.strokes", "circles, underlines, arrows, crossings-out, markers and bursts that draw themselves around the exact words",
         (_FX, "strokes-tricks", "Trazos")),
    Tool("Trucos Visuales", ("visual tricks", "cremallera", "zipper", "vaso que se llena", "fill the glass", "telon"), "vectorframes.tricks", "a zipper that opens the scene, a glass that fills, curtains, breaking, cutting, peeling, and transitions of paint, bars and iris",
         (_FX, "strokes-tricks", "Trucos")),
    Tool("Edición Cinética", ("kinetic editing", "edicion dinamica", "video cinetico", "video dinamico", "estilo cinetico", "muro de palabras", "letras infladas", "letras globo", "cuentakilometros", "word wall"), "vectorframes.kinetic",
         "a whole video in which something happens in every frame: living backgrounds, walls of words, inflated letters, figures that roll, blurred joins, and the sound of each strike", ("vf-kinetic", "", "")),
    Tool("Movimiento Elástico", ("elastic motion", "rubber hose", "animacion elastica", "movimiento expresivo", "dibujo animado", "letras que rebotan", "personaje de goma", "transicion liquida"), "vectorframes.elastic",
         "anything moves with weight and temper: journeys that gather, stretch and bounce, limbs of rubber, a shape that becomes others, letters with a body, whole characters, liquid transitions", ("vf-elastic", "", "")),
    Tool("Letra Viva", ("living lyrics", "lyric video", "video de letras", "video con letra", "letras de cancion", "video musical", "amv", "anime edit", "al ritmo de esta cancion", "al ritmo de mi cancion", "sobre esta cancion", "con la letra de la cancion", "palabras deformadas"), "vectorframes.lyric",
         "a video cut on a song that exists: words bent to fill the frame on each beat, syllables sung in colour, neon silhouettes that dance, flashes of two colours, worlds split in two, skies that jump", ("vf-lyrics", "", "")),
    Tool("Edición Reportaje", ("reportage editing", "editorial motion graphics", "estilo reportaje", "estilo documental", "video de investigacion", "buscador que escribe", "cifra de luces", "muro de escenas", "armarse con pixeles"), "vectorframes.reportage",
         "a narrated story told with evidence: words that appear as the voice says them, things assembled from pixels, figures in lights, a search that types itself, marks that find a face, a wall with all the scenes", ("vf-reportage", "", "")),
    Tool("Anuncio de Producto", ("product ad", "product advertisement", "video promocional", "video publicitario", "spot publicitario", "hamburguesa por capas"), "vectorframes.promo",
         "a whole advertisement without a voice: a product built layer by layer, bites, the old price crossed out and the new one that falls on it, seals, bands of running words, on a song composed for it", ("vf-promo", "", "")),
    Tool("Partículas", ("particles",), "vectorframes.particles", "confetti, sparks, dust, shock waves, rays and snow", (*_DRAW, "`vectorframes.particles`"), True),
    Tool("Hecho a Mano", ("handmade", "hand made", "acabado a mano", "gouache"), "finish=", "a painted, cut-paper, chalk or trembling surface on the element you choose", (*_DRAW, "`finish=`"), True),
    Tool("Filtro Dithering", ("dithering filter", "filtro pixelado", "filtro pixel", "filtro de dithering"), "python -m vectorframes render <slug> --dither", "the finished video in big pixels, few colours and woven tones",
         (*_KIT, "`--dither`")),
    Tool("Texturas de Imprenta", ("print textures", "texturas"), "vectorframes.textures", "halftone, hatching, grain and misregistered ink", (*_KIT, "`vectorframes.textures`")),
    Tool("Texto en Piezas", ("text in pieces", "texto animado", "split text", "contador animado"), "vectorframes.motion.SplitText", "letters, words or lines that move on their own, typing, and figures that roll",
         (*_KIT, "`vectorframes.motion`")),
    Tool("Metamorfosis", ("morphing", "morph"), "Path(d=, to=, morph=)", "one shape turns into another", (*_KIT, "Morphing"), True),
    Tool("Texto Dinámico", ("dynamic text", "texto de la voz", "texto que escribe la voz", "texto como el de xqc"), 'CAPTIONS = "dynamic" in look.py', "what the voice says is the layout: each word comes into focus when it is said, with its rows, colours and large figures made by the tool; a new project already has it. In a film of one file: `dynamic_text(composition, words)`", (*_API, "")),
    Tool("Subtítulos Vivos", ("live captions", "subtitulos animados", "kinetic captions"), "CAPTIONS in look.py", "captions word by word on the voice, with emphasis: `bold_pop`, `clean`, `neon`, `kinetic`", (*_API, "")),
    Tool("Imágenes Reales", ("real pictures", "real images"), "vectorframes.Picture, vectorframes.sprite", "screenshots, photographs and sprites inside the video", (*_API, ""), True),
    Tool("Logo Vectorial", ("vector logo", "logo svg"), "vectorframes.svgfile.load_svg", "a real SVG logo whose parts move, change colour or come apart", (*_DRAW, "`vectorframes.svgfile`")),
    Tool("Música Original", ("original music",), "python -m vectorframes music", "a score composed for the video, in seven moods or a song written by hand, which rises and stops with the story", ("vf-music", "", ""), True),
    Tool("Efectos de Sonido", ("sound effects", "sfx"), "vectorframes.sound", "49 synthesized effects placed on the exact word", ("vf-sound-design", "", ""), True),
)

# How people ask for an effect without its name, over plain words (no accents, no capitals).
# Words that mean ten other things ("portal", "luz", "bug") only count inside a phrase.
_AS = r"(?! de (?!la noche|noche|dia|madrugada|fondo|verdad|colores|terror|color|pixeles|arena|cerezo|sangre|fuego|lava))"     # "una lluvia de criticas" is not rain
_GO = r"(?:sal|entr|cruz|atraves|abr|aparec|lleg|viaj|cae|caig|trag|pas)\w*"
SEEN: dict[str, str] = {
    "efectos-climaticos": rf"(?:lluvia|tormenta|tornado|ventisca|niebla|neblina|nieve|nevada|inundacion|arcoiris|truenos|fog|mist|rain|storm|snow|blizzard|flood|rainbow){_AS}|llueve|llover|lluev\w+|lloviendo|nieva|nieve|nevar|nevando"
                          r"|inund(?:a|e|an|en|ar|ada|ado|arse|andose)|petalos|(?:parque|bosque|calle|templo|ciudad|jardin|barrio|arboles|escena|dia|tarde) (?:en|de) otono|hojas (?:secas|que caen|cayendo)|(?:el )?agua (?:sube|suba|subiendo|que sube)|raining|snowing|flooded",
    "fallos-digitales": r"glitch(?:es|ea|ee|eado|eada)?|como un bug|chispas|apagon|blackout|(?:va|vaya|van|corta|corte|cortan) la luz|se queda(?:n)? sin luz|(?:deshag\w+|deshac\w+|desintegr\w+|convier\w+|conviert\w+|disuelv\w+) (?:\w+ ){0,2}pixeles|sparks",
    "efectos-de-celebracion": rf"confetis?|serpentinas|pirotecnia|(?:lluev\w+|llover|caen|caigan|cayendo|estall\w+ en) (?:\w+ ){{0,2}}(?:monedas|billetes|dinero)|(?:monedas|billetes|dinero) (?:cayendo|que caen|que caigan)|fiesta{_AS}|falling money",
    "energia-y-magia": rf"(?:{_GO}) (?:\w+ ){{0,4}}portal|portal (?:que|se abre|brillante|morado|azul|verde)|(?:destellos|halo de luz|hechizo|luciernagas)|(?:desapare\w+|convier\w+|conviert\w+|desvane\w+) (?:\w+ )?en luz|through a portal",
    "efectos-espectaculares": rf"meteoritos?|asteroides?|tsunami{_AS}|maremoto|volcan(?:es)?|eclipse|(?:flot\w+) (?:\w+ ){{0,2}}sin peso|meteor",
    "efectos-de-destruccion": rf"explosion(?:es)?{_AS}|explot(?:a|e|an|en|ar|ando)|incendi(?:o|a|e|ar|arse|ado|ada)|en llamas|(?:se )?(?:derrumb|desmoron)\w+|terremoto|escombros|grietas|humo|explod(?:e|es|ing)|on fire|earthquake",
    "edicion-cinetica": r"motion graphics?|(?:\w+ )?(?:dinamic|adictiv|energic|cinetic|dopamin|frenetic)\w+|ritmo (?:rapido|frenetico)|mucho (?:movimiento|ritmo)|fast paced|high energy|addictive",
    "anuncio-de-producto": r"(?:anuncio|spot|comercial) (?:de|para) (?:mi|un|una|el|la|nuestr\w+)|(?:anuncio|spot|video) publicitario|ofertas? (?:de descuento|promocional|especial)|descuento promocional|promocion (?:de mi|de un|de una|especial)|marca (?:\w+ ){0,3}(?:ficticia|inventada)|advert\w*|commercial for|special offer",
    "movimiento-elastico": r"(?:movimientos?|animaci\w+|personajes?|graphics|video|short|formas?|letras) (?:\w+ ){0,2}(?:elastic|expresiv)\w+|como (?:de )?(?:goma|chicle)|(?<!deformacion )(?<!deformaciones )(?<!goma )(?<!cama )(?<!banda )elastic[oa]s?|bouncy|cartoony",
}
_TOLD = (r"\b(?:sobre|about|acerca de|explica\w*|explain\w*|cuent\w+|historia de|por que|why|how|como (?:se|funciona|nace|ocurre)|que es|que son|(?:habla|trata)\w* de(?:l)?|(?:video|short|reel|tiktok|clip)s? (?:de|del) (?!terror|miedo|humor|suspenso))\b")
_ASIDE = r"\b(?:y que|con|donde|mientras|en el que|en la que|with|where|while|usa|usando)\b"


def _shown_and_told(request: str) -> tuple[list[str], list[str]]:
    """The parts of a request that say what is seen, and those that say what it is about: "un short sobre un pueblo, con mucha niebla"."""
    shown, told = [], []
    titled = False
    for part, mark in zip(*[iter([*re.split(r"([.;:!?\n]+)", request), ""])] * 2, strict=True):
        if titled and words(part):                                             # "un short: el terremoto de Japon": after the colon comes the topic, up to "con niebla"
            aside = re.search(_ASIDE, words(part))
            told.append(words(part)[:aside.start()] if aside else words(part))
            shown += [words(part)[aside.start():]] if aside else []
            titled = False
            continue
        titled = ":" in mark and bool(re.search(r"\b(?:video|short|reel|tiktok|clip|tema|titulo|topic|title)s?\b[^,]*$", words(part)))
        about = False
        for i, piece in enumerate(re.split(r",", part)):
            said = words(piece)
            if i and about and not re.match(rf"(?:y |que |{_ASIDE})", said):    # "sobre GTA 6, su tormenta de criticas": still the topic
                aside = re.search(_ASIDE, said)                                # "en un bosque con niebla"
                told.append(said[:aside.start()] if aside else said)
                shown += [said[aside.start():]] if aside else []
                continue
            m = re.search(_TOLD, said)
            if not m:
                about = False
                shown.append(said)
                continue
            about = True
            before, after = said[:m.start()], said[m.end():]
            if m[0] == "sobre" and not re.search(r"\b(?:video|short|reel|tiktok|clip|historia|animacion|documental|algo)s?\b", before):   # "un eclipse sobre la ciudad": it is above it
                about = False
                shown += [before, after]
                continue
            shown.append(before)
            aside = re.search(_ASIDE, after)
            told.append(after[:aside.start()] if aside else after)
            shown += [after[aside.start():]] if aside else []
    return shown, told


def pick(name: str) -> Tool:
    """The tool called `name`, whatever its capitals, accents or hyphens; or the only one that a whole request names."""
    for t in TOOLS:
        if words(name) in _calls(t):
            return t
    if len(found := named_in(name)) == 1:
        return pick(found[0])
    raise ValueError(f"no tool {name!r}: use {', '.join(t.name for t in TOOLS)} (python -m vectorframes tools)")


def _calls(t: Tool) -> list[str]:
    return [words(n) for n in (t.name, *t.aliases)]


def named_in(request: str) -> list[str]:
    """The tools that a request asks for. An unmistakable name is enough; one word, or a name that may be the topic, needs "usa" or "herramienta" before it."""
    said, asked = [], []
    for part in re.split(r"[.;:!?\n]+", request):
        said.append(words(part))
        asked += [re.split(_STOP, x)[0] for x in re.split(_CUE, said[-1])[1:]]
    has = lambda where, call: any(re.search(rf"\b{re.escape(call)}\b", x) for x in where)
    shown = _shown_and_told(request)[0]
    return [t.name for t in TOOLS if any(has(asked, c) or (not t.common and " " in c and has(said, c)) for c in _calls(t)) or (t.slug in SEEN and _seen(t, said if t.slug == "anuncio-de-producto" else shown))]      # to be about an offer is to be an advertisement


def _seen(t: Tool, where: list[str], figurative: bool = False) -> str:
    """The words with which these phrases ask for an effect without its name, or "". figurative: "una tormenta de criticas" counts too."""
    asks = SEEN[t.slug].replace(_AS, "") if figurative else SEEN[t.slug]
    return next((m[0] for x in where if (m := re.search(rf"\b(?:{asks})\b", x))), "")


def hinted_in(request: str) -> dict[str, str]:
    """Effects that only the topic mentions, with the word: "un video sobre la niebla de Londres". They may fit, or not: whoever writes the video decides."""
    sure, told = named_in(request), _shown_and_told(request)[1]
    return {t.name: word for t in TOOLS if t.slug in SEEN and t.name not in sure and (word := _seen(t, told, figurative=True))}


def hints(project: str | Path) -> list[str]:
    """The same for a production, as lines for `new` and `status`."""
    from vectorframes.gates import setting

    now = {t.name for t in of(project)}
    return [f'"{word}" is in the request: {name} has it ready. If it is seen in a scene: {command(pick(name), project)}' for name, word in hinted_in(setting(project, "Request")).items() if name not in now]


def of(project: str | Path) -> list[Tool]:
    """The tools of a production: the `- Tools:` line of its brief.md."""
    from vectorframes.gates import setting

    return [pick(n) for n in setting(project, "Tools").split(",") if words(n) not in ("", "none")]


def command(t: Tool, project: str | Path | None = None) -> str:
    return f"python -m vectorframes tools {t.slug}" + (f" --project {project}" if project else "")


def read(name: str, project: str | Path | None = None) -> str:
    """How to use a tool, ready to print. With a project it is written in brief.md and recorded."""
    t = pick(name)
    skill, ref, heading = t.doc
    _, path = skills.locate(skill, ref or None)
    text = skills.body(path.read_text(encoding="utf-8"))
    if heading:
        parts = [p for p in re.split(r"^(?=## )", text, flags=re.MULTILINE) if p.startswith(f"## {heading}")]
        if not parts:
            raise ValueError(f"{path} has no section {heading!r}: correct the row of {t.name!r} in vectorframes/catalog.py")
        text = parts[0].strip()
    if project is not None:
        now = of(project)
        if t not in now:
            _write_brief(Path(project) / "brief.md", [*now, t])
            from vectorframes import beats
            from vectorframes.project import LIVELY, wire

            if t.slug in LIVELY and not beats.is_pulse(project):
                wire(project)
        skills.record_read(project, f"tool/{t.slug}", path)
    kept = f"\nApproved by the user ({t.approved}): use it as it is. A change of its look needs their word; a new option that leaves the old look as it was does not." if t.approved else ""
    return f"# {t.name}: {t.what}{kept}\nIn code: {t.code}. Seen in: python -m vectorframes preview examples/tools.py\n\n{text}\n\n[end of {t.name}, from {path}]"


def _write_brief(brief: Path, tools: list[Tool]) -> None:
    md, line = brief.read_text(encoding="utf-8"), f"- Tools: {', '.join(t.name for t in tools)}"
    new, n = re.subn(r"^- Tools:.*$", line, md, count=1, flags=re.MULTILINE)
    if not n:                                                                  # a brief from before the tools had names
        new = re.sub(r"^(- (?:Style|Request):.*)$(?!\n- Style:)", lambda m: f"{m[1]}\n{line}", md, count=1, flags=re.MULTILINE)
    brief.write_text(new, encoding="utf-8")


def missing(project: str | Path, stage_skills: list[str]) -> list[str]:
    """The commands that explain the tools the user named, for a stage that draws, while they have not been read."""
    if not set(stage_skills) & set(USED_BY):
        return []
    seen = {r["doc"] for r in skills.load_log(project)["reads"]}
    return [command(t, project) for t in of(project) if f"tool/{t.slug}" not in seen]


def listing() -> str:
    wide = max(len(t.name) for t in TOOLS)
    return "\n".join(f"{t.name:<{wide}}  {t.what}{f' [approved by the user: {t.approved}]' if t.approved else ''}" for t in TOOLS)
