# VectorFrames

Deterministic **vector motion graphics** for ads and vertical short-form video (TikTok, Instagram Reels,
YouTube Shorts). Scenes are written in Python with VectorFrames' own vector element system and compiled to a
**HyperFrames** project that renders to MP4. The narration drives everything: word-level timings place cuts,
captions, reveals and procedural sound effects on the exact word.

![demo](examples/spot_demo.gif)

<p align="center"><a href="#pixelbeat"><img src="styles/pixelbeat/images/rayos_x.gif" width="360" alt="Video style pixelbeat: the shell of a drill turns to glass, and its motor, gears and batteries are cut in half"></a><br>
<b>Estilo de video: <a href="#pixelbeat">pixelbeat</a></b> · Rayos X de un taladro, con cada paso al ritmo de la música</p>

Built to be operated by AI coding agents; the production workflow and its skills live in
[`AGENTS.md`](AGENTS.md) and [`.claude/skills/`](.claude/skills). `python -m vectorframes status` tells any agent where
a project is and what to do next.

**In this page:** [tools by name](#tools-ask-for-them-by-name) · [styles by name](#styles-ask-for-a-look-by-its-name) · [what it is](#what-is-vectorframes) · [install](#install) · [commands](#commands)

## Tools: ask for them by name
Everything below is ready to use in a video. Say the name in your request, in Spanish or in English, and the agent recognises it, writes it in the
brief and reads how that tool works before drawing. Capitals and accents do not matter, and several can be combined:

> **Haz un short sobre** ... **Usa la Mano Gigante para llevarse la palabra "gratis" y los Gráficos Animados para los precios.**
> *(Make a short about ... Use the Mano Gigante to take the word "gratis" away and the Gráficos Animados for the prices.)*

The names are optional for the effects: *"un bosque con niebla"* or *"que caiga confeti cuando gane"* is enough.

A **tool** is one thing inside the video. A [**style**](#styles-ask-for-a-look-by-its-name) is the look of all of it. Each phrase in *italics* below is a request that works as it is.

| For | Names |
|---|---|
| A big gesture | [Mano Gigante](#mano-gigante) · [Lápiz Gigante · Goma Gigante · Imán Gigante · Lupa Gigante](#giant-things) |
| Movement, 3D and light | [Movimientos Vivos · Cámara 3D · Shaders · Deformación Elástica · Trazos a Mano · Trucos Visuales](#movement) |
| A video that never stops | [Edición Cinética](#edición-cinética): walls of words, inflated letters, rolling figures, blurred joins, each strike with its sound |
| Maps and globe | [Globo Terráqueo](#maps-and-globe): Vuelo por el Globo · Giro al Lugar<br>[Mapa Animado](#maps-and-globe): Zoom al País · Ruta con Paradas · Travesía en Barco · Mapa de Datos |
| Things with a personality | [ShapeGuys](#shapeguys): 40 shapes and objects that feel, fly and walk |
| Characters | [Personajes Geométricos · Siluetas Articuladas · Mascota Expresiva](#characters)<br>Ready, by their role: [Elenco Irasutoya](#elenco-irasutoya)<br>Saved, by their name: [Makima](#saved-characters) |
| Places with light | [Escenarios 3D](#escenarios-3d): [every ready place](docs/PLACES.md), at five hours of the day |
| Weather | [Efectos Climáticos](#efectos-climáticos): rain, storm and thunder, tornado, heat, sandstorm, snow, blizzard, fog, petals, autumn, aurora, rainbow, flood |
| Energy and magic | [Energía y Magia](#energía-y-magia): portals, auras, glowing particles, speed lines, passages between places |
| Hooks of a whole world | [Efectos Espectaculares](#efectos-espectaculares): meteorite, tsunami, volcano, eclipse, zero gravity |
| Destruction | [Efectos de Destrucción](#efectos-de-destrucción): explosion, smoke, fire, debris, cracks, earthquake |
| Failures | [Fallos Digitales](#fallos-digitales): glitch, blue screen, blackout with sparks, a world that comes apart in pixels |
| Celebration and money | [Efectos de Celebración](#efectos-de-celebración): confetti, fireworks, coins, banknotes, party |
| The body and what harms it | [Cuerpo por Dentro · Serpientes](#cuerpo-por-dentro) |
| Places | [Escenario en Perspectiva · Naturaleza Viva · Paisaje Píxel](#places) |
| To tell what happened | [Línea de Tiempo en Camino · en Cinta · en Sendero · en Horizonte · en Épocas](#línea-de-tiempo) |
| To explain | [Nombres y Globos · Gráficos Animados · Pantallas y Terminal · Vista Isométrica](#to-explain) |
| Text and shapes | [Texto Dinámico](#texto-dinámico) · [Texto en Piezas · Subtítulos Vivos · Metamorfosis](#text-and-shapes) |
| Surface and energy | [Partículas · Hecho a Mano · Texturas de Imprenta · Filtro Dithering](#surface-and-energy) |
| Real things | [Imágenes Reales · Logo Vectorial](#real-things) |
| Sound | [Música Original · Efectos de Sonido](#sound) |

### Mano Gigante
*(giant hand)* A big flat hand, jointed in every finger, that comes from outside the frame and takes people, words and cards between its index and thumb.

> *"Usa la Mano Gigante para levantar al personaje y dejarlo en otro sitio"*

| Moves a person | Swaps a word | Brings a card | Taps, flicks and approves |
|---|---|---|---|
| <img src="docs/images/tools/mano-gigante-person.gif" width="200" alt="A giant hand lifts a frightened woman and drops her on another block"> | <img src="docs/images/tools/mano-gigante-words.gif" width="200" alt="One hand takes a word away and another brings a different one"> | <img src="docs/images/tools/mano-gigante-cards.gif" width="200" alt="A gloved hand brings a card by its corner"> | <img src="docs/images/tools/mano-gigante-flick.gif" width="200" alt="A finger presses a button, sends a word flying and gives a thumbs-up"> |

- **What it does**: grab, bring, move, release, throw, tap, flick, point and leave, each on the exact word. What it holds swings with its own weight.
- **What you choose**: colour of the skin, sleeve and cuff (or a cartoon glove), size, the side it comes from, and a flat or handmade surface.
- **Ten poses**, or your own angles for each joint:

![The ten poses of the hand](docs/images/tools/mano-gigante-poses.jpg)

Source of the four: [`examples/bighand.py`](examples/bighand.py). Everything it accepts: [`hand.md`](.claude/skills/vf-giant-props/references/hand.md).

### Giant things
Four big objects that do what they are for. **The name to say is over each GIF.** Put it in this sentence:

> **Utiliza** [the name] **para una animación de** [what happens]
>
> *"Utiliza la Goma Gigante para una animación de borrar las palabras finales"*

**On their own**

| Lápiz Gigante | Goma Gigante | Imán Gigante | Lupa Gigante |
|:---:|:---:|:---:|:---:|
| <img src="docs/images/tools/lapiz-gigante.gif" width="210" alt="A pencil draws an arrow and scribbles until a tree appears"> | <img src="docs/images/tools/goma-gigante.gif" width="210" alt="An eraser removes the label BETA"> | <img src="docs/images/tools/iman-gigante.gif" width="210" alt="A magnet lifts the letters of LIKES and drops them"> | <img src="docs/images/tools/lupa-gigante.gif" width="210" alt="A magnifying glass finds a bug in the code"> |
| Writes by hand, draws, underlines, circles, crosses out, and makes any drawing appear as it scribbles. | Really removes a drawing, a word or part of a line, over any background, with crumbs. | Attracts words, coins or people, carries them, drops them or throws them away. | Enlarges what is under the glass, and shows what was hidden. |
| *"Utiliza el Lápiz Gigante para escribir la palabra gratis"* | *"Utiliza la Goma Gigante para borrar las palabras finales"* | *"Utiliza el Imán Gigante para llevarse las monedas"* | *"Utiliza la Lupa Gigante para enseñar la letra pequeña"* |

**In the hand**

| Mano Gigante con el Lápiz Gigante | Mano Gigante con la Goma Gigante | Mano Gigante con el Imán Gigante | Mano Gigante con la Lupa Gigante |
|:---:|:---:|:---:|:---:|
| <img src="docs/images/tools/mano-gigante-pencil.gif" width="210" alt="The hand writes GRATIS with a pencil, underlines it and adds the small print"> | <img src="docs/images/tools/mano-gigante-eraser.gif" width="210" alt="The hand rubs out the words para siempre and crumbs fall"> | <img src="docs/images/tools/mano-gigante-magnet.gif" width="210" alt="The hand holds a magnet that takes the coins of a player, and then the player"> | <img src="docs/images/tools/mano-gigante-lens.gif" width="210" alt="The hand passes a magnifying glass over a contract and finds: vendemos tus datos"> |
| *"Utiliza la Mano Gigante con el Lápiz Gigante para subrayar el precio"* | *"Utiliza la Mano Gigante con la Goma Gigante para borrar la mentira"* | *"Utiliza la Mano Gigante con el Imán Gigante para quitarle el dinero al jugador"* | *"Utiliza la Mano Gigante con la Lupa Gigante para leer el contrato"* |

Colours, sizes and the side they come from are yours. Source: [`examples/bigtools.py`](examples/bigtools.py). The agent finds them in the skill [`vf-giant-props`](.claude/skills/vf-giant-props/SKILL.md).

### Línea de Tiempo
*(timeline)* Dates that arrive on the exact word, with their title, their text and their drawing. Five animations. **The name to say is over each GIF.** Put it in this sentence:

> **Utiliza** [the name] **para una animación de** [what happened]
>
> *"Utiliza la Línea de Tiempo en Cinta para una animación de la espera entre GTA V y GTA VI"*

| Línea de Tiempo en Camino | Línea de Tiempo en Cinta | Línea de Tiempo en Sendero |
|:---:|:---:|:---:|
| <img src="docs/images/tools/linea-de-tiempo-road.gif" width="240" alt="A line goes down through five consoles; each one opens with its drawing, and at the end all are seen"> | <img src="docs/images/tools/linea-de-tiempo-tape.gif" width="240" alt="A ruler runs under a needle while the year rolls from 1997 to 2026"> | <img src="docs/images/tools/linea-de-tiempo-path.gif" width="240" alt="A car travels along a winding road from Git to Copilot"> |
| It is walked: each date opens when it arrives. To tell a story. | True time under a needle, with the year rolling. To feel a long wait. | Seen whole, with your own traveller. To sum up. |
| *"Utiliza la Línea de Tiempo en Camino para contar la historia de las consolas"* | *"Utiliza la Línea de Tiempo en Cinta para mostrar los años sin un juego nuevo"* | *"Utiliza la Línea de Tiempo en Sendero para resumir la vida de GitHub"* |

| Línea de Tiempo en Horizonte | Línea de Tiempo en Épocas |
|:---:|:---:|
| <img src="docs/images/tools/linea-de-tiempo-depth.gif" width="240" alt="Plates with the days of Apollo 11 come from the horizon"> | <img src="docs/images/tools/linea-de-tiempo-lanes.gif" width="240" alt="The bars of three handheld consoles grow side by side as the years go by"> |
| What is next comes from far away as a "?". For suspense. | Periods side by side. To compare who lived when. |
| *"Utiliza la Línea de Tiempo en Horizonte para contar los días del Apolo 11"* | *"Utiliza la Línea de Tiempo en Épocas para comparar las portátiles de Sony y Nintendo"* |

- **What it does**: goes to any date, goes back and rewinds, stops where the voice stops, shows them all at the end and says how much time went by.
- **What it understands**: years, months, days, hours and years before Christ. A rumour is drawn hollow and says *por confirmar*.
- **What you choose**: colours, drawings or real pictures for each date, who travels, and whether what is next is a secret.

Source of the five: [`examples/chronology.py`](examples/chronology.py). The agent finds them in the skill [`vf-timelines`](.claude/skills/vf-timelines/SKILL.md).

### Maps and globe
The real Earth, as a ball that turns (**Globo Terráqueo**) or flat (**Mapa Animado**): 250 countries and territories and almost 5,000 cities, called by their name in Spanish or English. **The name to say is over each GIF.** Put it in this sentence:

> **Utiliza** [the name] **para una animación de** [what happens]
>
> *"Utiliza Zoom al País para una animación de acercarse a México"*

| Vuelo por el Globo | Giro al Lugar | Zoom al País |
|:---:|:---:|:---:|
| <img src="docs/images/tools/globo-terraqueo-flight.gif" width="260" alt="The globe turns with a plane that flies from Santiago to Tokyo"> | <img src="docs/images/tools/globo-terraqueo-place.gif" width="260" alt="The globe spins, stops on Japan and a pin falls on Kyoto"> | <img src="docs/images/tools/mapa-animado-country.gif" width="260" alt="Chile lights up in America and the camera flies to it"> |
| A plane goes from one city to another, and the globe turns with it. | The globe spins fast, stops on a place and comes closer; a pin falls. | From a continent to one country, which lights up with its name. |
| *"Utiliza Vuelo por el Globo para ir de Lima a Madrid"* | *"Utiliza Giro al Lugar para mostrar dónde nació Nintendo"* | *"Utiliza Zoom al País para llegar a Argentina"* |

| Ruta con Paradas | Travesía en Barco | Mapa de Datos |
|:---:|:---:|:---:|
| <img src="docs/images/tools/mapa-animado-journey.gif" width="260" alt="A train goes from Lisbon to Berlin on a paper map"> | <img src="docs/images/tools/mapa-animado-voyage.gif" width="260" alt="A ship goes from Cadiz to Santo Domingo and Veracruz"> | <img src="docs/images/tools/mapa-animado-data.gif" width="260" alt="Five countries of South America coloured by their area"> |
| A train, a car or a plane travels through several cities, with their names. | A ship sails around the coasts and leaves its wake. | Each country takes a colour by its figure, and shows it. |
| *"Utiliza Ruta con Paradas para la gira de Lisboa a Berlín en tren"* | *"Utiliza Travesía en Barco para el viaje de Cádiz a Veracruz"* | *"Utiliza Mapa de Datos para comparar los jugadores por país"* |

For anything else, say *"Usa el Globo Terráqueo para..."* or *"Usa el Mapa Animado para..."*: light up groups ("Unión Europea", "América Latina"), drop pins, follow a traveller, turn slowly.
Colours are yours, or one of four palettes: `earth`, `day`, `night` and `paper`. Source: [`examples/world.py`](examples/world.py). The agent finds them in the skill [`vf-maps`](.claude/skills/vf-maps/SKILL.md). Outlines from [Natural Earth](https://www.naturalearthdata.com), public domain.

### Escenarios 3D
Places in flat, warm art with a real sun: shadows of sky blue with a thin red-orange edge, a small crayon finish, lamps at night. A character stands in them and throws a shadow, and the camera walks. **Each one exists at dawn, morning, noon, afternoon and night** (*amanecer, mañana, mediodía, tarde, noche*):

![A Japanese noodle stall under a tree in blossom, at five hours of the day](docs/images/tools/escenarios-3d-noodle-stall.jpg)
![The dining room of a Japanese house, at five hours of the day](docs/images/tools/escenarios-3d-dining-room.jpg)

**[All the places, with their pictures](docs/PLACES.md)**

Say *"Usa los Escenarios 3D: el puesto de fideos japoneses de noche, con la chica en el mostrador"*, or ask for a new one: *"Haz un Escenario 3D de una estación de tren al atardecer"*.
`python -m vectorframes place noodle-stall` paints this sheet, and `place my_place.py` that of your own. The agent finds how to build them, with the exact look, in the skill [`vf-places`](.claude/skills/vf-places/SKILL.md). Source: [`examples/places.py`](examples/places.py); a small one to copy: [`examples/place_starter.py`](examples/place_starter.py).

### Efectos Climáticos
*(weather effects)* Rain, a storm with bolts and thunder, a tornado, a day of heat, a sandstorm, snow, a blizzard, fog, petals, autumn, an aurora, a rainbow and a flood, over any Escenario 3D or flat scene. The light changes with them, lamps turn on, the floor fills with puddles, and each one brings its sound.

| Lluvia | Tormenta y truenos | Tornado | Día caluroso | Tormenta de arena |
|:---:|:---:|:---:|:---:|:---:|
| <img src="docs/images/tools/efectos-climaticos-lluvia.gif" width="170" alt="Rain over a Japanese noodle stall, with puddles"> | <img src="docs/images/tools/efectos-climaticos-tormenta.gif" width="170" alt="Bolts over a street of Tokyo at night"> | <img src="docs/images/tools/efectos-climaticos-tornado.gif" width="170" alt="A tornado on a desert road takes a sign that says Tornado"> | <img src="docs/images/tools/efectos-climaticos-calor.gif" width="170" alt="A great sun over the desert and a tumbleweed that rolls"> | <img src="docs/images/tools/efectos-climaticos-arena.gif" width="170" alt="Sand runs through the air of the desert"> |
| *"Usa los Efectos Climáticos: lluvia sobre el puesto de fideos"* | *"Haz una tormenta y truenos cuando se cae el servidor"* | *"Con el efecto de un tornado que se lleve la palabra gratis"* | *"Muestra un día caluroso en el desierto"* | *"Con una tormenta de arena en la carretera del desierto"* |

| Nieve | Ventisca | Niebla | Pétalos de cerezo |
|:---:|:---:|:---:|:---:|
| <img src="docs/images/tools/efectos-climaticos-nieve.gif" width="190" alt="Snow at night on the roofs of a noodle stall and on the title"> | <img src="docs/images/tools/efectos-climaticos-ventisca.gif" width="190" alt="A blizzard in the forest takes the title away"> | <img src="docs/images/tools/efectos-climaticos-niebla.gif" width="190" alt="Fog between old houses closes over the title"> | <img src="docs/images/tools/efectos-climaticos-petalos.gif" width="190" alt="Cherry petals run through a quiet street"> |
| *"Con nieve de noche en el puesto de fideos"* | *"Una ventisca se lleva la palabra"* | *"Que la niebla se trague el nombre de la empresa"* | *"Con pétalos de cerezo en la calle"* |

| Hojas de otoño | Aurora boreal | Arcoíris | Inundación |
|:---:|:---:|:---:|:---:|
| <img src="docs/images/tools/efectos-climaticos-otono.gif" width="190" alt="A gust of autumn leaves in a park takes the title"> | <img src="docs/images/tools/efectos-climaticos-aurora.gif" width="190" alt="An aurora over the mountains of the forest"> | <img src="docs/images/tools/efectos-climaticos-arcoiris.gif" width="190" alt="A rainbow is drawn behind a temple"> | <img src="docs/images/tools/efectos-climaticos-filtracion.gif" width="190" alt="A room of servers is flooded, the title falls into the water, a duck floats"> |
| *"El parque en otoño"* | *"Una aurora boreal sobre el bosque"* | *"Que salga un arcoíris detrás del templo"* | *"Inunda la sala de servidores cuando digo filtración"* |

They work at the five moments of the day; in a room or a train they stay behind the windows. The aurora is for the night and the rainbow for the day; the flood also enters rooms. The tornado, the wind, the fog and the water take away what you say. Over any drawing, too:

<img src="docs/images/tools/efectos-climaticos.gif" width="260" alt="A storm over a small house and a tree, with two bolts">

`python -m vectorframes place noodle-stall --weather storm` paints a place under a weather. Source: [`examples/weather.py`](examples/weather.py) and [`examples/nature.py`](examples/nature.py). The agent finds them in the skill [`vf-weather`](.claude/skills/vf-weather/SKILL.md).

### Energía y Magia
*(energy and magic)* Portals, auras, glowing particles and speed lines, over any Escenario 3D or flat scene. They light the floor and the people around them, stand in the depth of the place, and each one brings its sound. Some of them take the viewer to the next scene without a cut.

| Portal | Aura de poder | Aura de calma | Aura oscura | Partículas brillantes |
|:---:|:---:|:---:|:---:|:---:|
| <img src="docs/images/tools/energia-y-magia-portal.gif" width="170" alt="A violet portal opens in a forest and a girl jumps out of it"> | <img src="docs/images/tools/energia-y-magia-poder.gif" width="170" alt="Golden flames of energy run up a girl among the speed lines of a manga"> | <img src="docs/images/tools/energia-y-magia-calma.gif" width="170" alt="A girl in a temple inside a still blue light with stars that turn around her"> | <img src="docs/images/tools/energia-y-magia-oscura.gif" width="170" alt="Black flames with a violet edge around a man in a server room"> | <img src="docs/images/tools/energia-y-magia-particulas.gif" width="170" alt="A sign made of light on a beach"> |
| *"Usa Energía y Magia: que salga de un portal en el bosque"* | *"Ponle un aura de poder cuando supera las cien mil estrellas"* | *"Con un aura de calma en el templo"* | *"Muestra a la empresa con un aura oscura"* | *"Que el logo aparezca con partículas brillantes"* |

**From one place to the next**: a portal that shows the next scene and swallows the picture, a whip among speed lines, a wave of light.

| Portal | Látigo | Ola de luz |
|:---:|:---:|:---:|
| <img src="docs/images/tools/energia-y-magia-ciudad.gif" width="200" alt="A portal in a street of Tokyo shows a desert, grows and becomes the whole picture"> | <img src="docs/images/tools/energia-y-magia-latigo.gif" width="200" alt="The picture whips from a server room to a beach among speed lines"> | <img src="docs/images/tools/energia-y-magia-ola.gif" width="200" alt="A wave of golden stars turns a beach into a street of Tokyo"> |
| *"Cambia de escenario con un portal mágico"* | *"Pasa a la playa con líneas de velocidad"* | *"Pasa a la ciudad con partículas mágicas"* |

Over any drawing, too:

<img src="docs/images/tools/energia-y-magia.gif" width="260" alt="A portal opens on a flat hill, drinks the word ayer, and a ShapeGuy shines with an aura">

`python -m vectorframes preview examples/magic.py --real --at 1.1 2.0` paints them as in the video. Source: [`examples/magic.py`](examples/magic.py). The agent finds them in the skill [`vf-magic`](.claude/skills/vf-magic/SKILL.md).

### Efectos Espectaculares
*(spectacular effects)* A meteorite, a tsunami, a volcano, an eclipse and zero gravity, for the first seconds of a video. Over any Escenario 3D or flat scene: the light changes while you look, things tremble, float or are swept away, and each one brings its sound.

| Meteorito | Tsunami | Volcán | Eclipse | Gravedad cero |
|:---:|:---:|:---:|:---:|:---:|
| <img src="docs/images/tools/efectos-espectaculares-meteorito.gif" width="170" alt="A ball of fire falls behind a quiet street and the sky burns"> | <img src="docs/images/tools/efectos-espectaculares-tsunami.gif" width="170" alt="A wall of water grows behind a street of Tokyo and covers the picture"> | <img src="docs/images/tools/efectos-espectaculares-volcan.gif" width="170" alt="A volcano bursts behind a beach with a lighthouse"> | <img src="docs/images/tools/efectos-espectaculares-eclipse.gif" width="170" alt="The moon covers the sun over the desert and the crown opens"> | <img src="docs/images/tools/efectos-espectaculares-gravedad.gif" width="170" alt="Everything in a gamer room comes off the floor"> |
| *"Abre con un meteorito que cae detrás de la ciudad"* | *"Que un tsunami tape la pantalla y salga la siguiente escena"* | *"Un volcán en erupción cuando estalla la polémica"* | *"Un eclipse cuando cierra el estudio"* | *"Con gravedad cero en el cuarto gamer"* |

The meteorite can fall on a spot of the place or break your word; the tsunami can leave the street flooded; the eclipse at night is a red moon. Over any drawing, too:

<img src="docs/images/tools/efectos-espectaculares.gif" width="260" alt="A volcano bursts behind a small house and a tree">

`python -m vectorframes place quiet-street --event meteorito --at 1.8` paints one. Source: [`examples/spectacle.py`](examples/spectacle.py). The agent finds them in the skill [`vf-spectacle`](.claude/skills/vf-spectacle/SKILL.md).

### Efectos de Destrucción
*(destruction effects)* An explosion, smoke, fire, debris, cracks and an earthquake, over any Escenario 3D or flat scene. They light the place and throw real shadows, the camera trembles, the buildings lean, your words break into blocks or burn, and each one brings its sound.

| Explosión | Incendio | Terremoto y grietas | Derrumbe | Humo |
|:---:|:---:|:---:|:---:|:---:|
| <img src="docs/images/tools/efectos-de-destruccion-explosion.gif" width="170" alt="A ball of fire opens in a street of Tokyo at night and the title breaks into blocks"> | <img src="docs/images/tools/efectos-de-destruccion-incendio.gif" width="170" alt="A shop of consoles on fire, and the title burns with it"> | <img src="docs/images/tools/efectos-de-destruccion-terremoto.gif" width="170" alt="An old street trembles, its houses lean and the floor cracks"> | <img src="docs/images/tools/efectos-de-destruccion-derrumbe.gif" width="170" alt="The ceiling of a studio falls in pieces that bounce and stay"> | <img src="docs/images/tools/efectos-de-destruccion-humo.gif" width="170" alt="Smoke rises from a server until it catches fire"> |
| *"Usa los Efectos de Destrucción: una explosión en la calle cuando digo cierre"* | *"Haz un incendio en la tienda y que se queme el título"* | *"Que un terremoto sacuda la calle y se abran grietas"* | *"Con escombros que caen del techo del estudio"* | *"Que salga humo negro del servidor"* |

They mix with each other and with the [weather](#efectos-climáticos). Over any drawing, too:

<img src="docs/images/tools/efectos-de-destruccion.gif" width="260" alt="An explosion beside a small house breaks the word adiós into blocks">

`python -m vectorframes place old-street --destruction explosion` paints a place with one. Source: [`examples/destruction.py`](examples/destruction.py). The agent finds them in the skill [`vf-destruction`](.claude/skills/vf-destruction/SKILL.md).

### Fallos Digitales
*(digital failures)* The world itself fails: a glitch, a blue screen, a blackout with sparks and a world that comes apart in pixels, over any Escenario 3D or flat scene, each one with its sound.

| Glitch | Pantalla azul | Apagón con chispas | Mundo en píxeles | Cambio de escena |
|:---:|:---:|:---:|:---:|:---:|
| <img src="docs/images/tools/fallos-digitales-glitch.gif" width="170" alt="A street of Tokyo tears, and a building loses its texture"> | <img src="docs/images/tools/fallos-digitales-azul.gif" width="170" alt="The sky and the signs of a crossing turn into a blue screen with a sad face"> | <img src="docs/images/tools/fallos-digitales-apagon.gif" width="170" alt="The lamps of a street go off and sparks bounce on the floor"> | <img src="docs/images/tools/fallos-digitales-pixeles.gif" width="170" alt="A noodle stall comes apart in cubes and the girl is left alone"> | <img src="docs/images/tools/fallos-digitales-cambio.gif" width="170" alt="A forest comes apart in cubes and a room of servers appears"> |
| *"Usa los Fallos Digitales: un glitch que rompe la calle cuando digo bug"* | *"Que salga una pantalla azul cuando se cae el juego"* | *"Haz un apagón con chispas en la calle de Tokio"* | *"Que el puesto de fideos se deshaga en píxeles"* | *"Pasa del bosque a los servidores deshaciéndolo en píxeles"* |

Over any drawing, too, and together with the weather (a storm whose bolt takes the light away):

<img src="docs/images/tools/fallos-digitales.gif" width="260" alt="A flat scene with a house comes apart in pixels">

`python -m vectorframes place tokyo-street --fault blackout --at 1.9` paints a place while it fails. Source: [`examples/faults.py`](examples/faults.py). The agent finds them in the skill [`vf-faults`](.claude/skills/vf-faults/SKILL.md).

### Efectos de Celebración
*(celebration effects)* Confetti, fireworks, and a rain of coins or banknotes, inside any Escenario 3D or flat scene. Every piece has weight: it passes behind people and walls, lands on tables, roofs and floor, and stays there. It never covers a face, and each one brings its sound.

| Confeti | Fuegos artificiales | Lluvia de monedas | Lluvia de billetes | Fiesta |
|:---:|:---:|:---:|:---:|:---:|
| <img src="docs/images/tools/efectos-de-celebracion-confeti.gif" width="170" alt="Two cannons of confetti in front of a console shop, and a title that jumps out"> | <img src="docs/images/tools/efectos-de-celebracion-fuegos.gif" width="170" alt="Fireworks light a street of Tokyo and write 10M in the sky"> | <img src="docs/images/tools/efectos-de-celebracion-monedas.gif" width="170" alt="Gold coins fall in a park and pile up"> | <img src="docs/images/tools/efectos-de-celebracion-billetes.gif" width="170" alt="Banknotes swing down over a noodle stall"> | <img src="docs/images/tools/efectos-de-celebracion-fiesta.gif" width="170" alt="Fireworks over the sea and confetti in front"> |
| *"Usa los Efectos de Celebración: confeti cuando se lanza la consola"* | *"Con fuegos artificiales que escriban 10M sobre la calle de Tokio"* | *"Haz una lluvia de monedas en el parque"* | *"Con una lluvia de billetes sobre el puesto de fideos"* | *"Termina con un efecto de fiesta en la playa"* |

A price can burst into coins, or a title jump out of the confetti. The sign of the money ($, €, ¥, £ or a star) and the colours are yours. Over any drawing, too:

<img src="docs/images/tools/efectos-de-celebracion.gif" width="260" alt="A sign with a price swells and bursts into gold coins that stay on the floor">

`python -m vectorframes place park --celebration monedas --at 2.5` paints a place with one of them. Source: [`examples/celebration.py`](examples/celebration.py). The agent finds them in the skill [`vf-celebration`](.claude/skills/vf-celebration/SKILL.md).

### Cuerpo por Dentro
*(inside the body)* Skin, a blood vessel, cells with a face, venom, antibodies, clots and wounds that heal, in big dithered pixels. The camera goes into a character and comes out again. Made for medical shorts that loop, with everything on the music.

| Cuerpo por Dentro | Serpientes |
|:---:|:---:|
| <img src="docs/images/tools/cuerpo-por-dentro.gif" width="260" alt="Green enzymes cut the golden net of a blood vessel, red cells escape and the wall closes again"> | <img src="docs/images/tools/serpientes.gif" width="260" alt="A coiled snake draws back and bites a boot"> |
| *"Usa el Cuerpo por Dentro para mostrar cómo cicatriza una herida"* | *"Usa las Serpientes: una víbora que muerde a un excursionista"* |

**A whole medical short**, without a voice, on the beat and in a perfect loop: *"Haz un short médico de cómo se cierra un corte en el dedo"*. The skill [`vf-medical-short`](.claude/skills/vf-medical-short/SKILL.md) prepares the project with a film that already works, to be told again with another story. The first one: [`projects/mordedura-serpiente`](projects/mordedura-serpiente/beats.md). The agent finds them in the skill [`vf-body`](.claude/skills/vf-body/SKILL.md).

### Repositorios de GitHub
**A whole short about a repository**, without a voice, on the beat and in a perfect loop: *"Haz un short sobre el repositorio de GitHub ollama/ollama"*, or *"Recomiéndame 5 repositorios de GitHub para aprender a programar"*. The skill [`vf-repo-short`](.claude/skills/vf-repo-short/SKILL.md) prepares the project with a film that already works, and `python -m vectorframes repo owner/name --project <slug>` brings its stars, licence, languages, dates and commits from GitHub, with the day on which they were true. The card of a repository, a belt of machines that shows how anything is done step by step, and a number that counts up serve in any video (`vectorframes.repo_pieces`).

### Noticias y polémicas
**A whole short about news, a trend or a controversy**, without a voice and in a perfect loop: *"Haz un short sobre la polémica de Ubisoft con The Crew"*. The skill [`vf-news-short`](.claude/skills/vf-news-short/SKILL.md) prepares the project with a film that already works: the blow, the fact with its source, what came after, the best reason of each side and how it stands today. `check` refuses a figure on a sign that is not in research.md. The front page, the stamps (CONFIRMADO, EN CURSO, NO SE SABE...), the calendar and the scales serve in any video (`vectorframes.news_pieces`).

### Movement
Everything that an expert in After Effects or Alight Motion would do, ready to use on a word, a character, a logo or a picture. **The name to say is over each GIF.** Put it in this sentence:

> **Utiliza** [the name] **para** [what happens]
>
> *"Utiliza los Movimientos Vivos para que el logo haga headbop con la música"*

| Movimientos Vivos | Cámara 3D | Shaders |
|:---:|:---:|:---:|
| <img src="docs/images/tools/movimientos-vivos.gif" width="260" alt="The letters of DALE fall one by one and a radio dances to the beat"> | <img src="docs/images/tools/camara-3d.gif" width="260" alt="A camera flies over a neon floor between towers, towards solid letters that say 3D"> | <img src="docs/images/tools/shaders.gif" width="260" alt="A neon sign turns on with failures, says GAME OVER and breaks up"> |
| 45 movements with weight: entrances, dances, blows and exits, to the beat of the song if you want. | A camera that flies between layers (parallax), cards with two faces, boxes, carousels and solid letters, and that focuses. | Light, lens and surface: bloom, neon, glitch, colours apart, water, heat, burning, motion blur, VHS. |
| *"Utiliza los Movimientos Vivos para que el título caiga y rebote"* | *"Utiliza la Cámara 3D para volar hasta el nombre del juego"* | *"Utiliza los Shaders para un letrero de neón que falla"* |

| Deformación Elástica | Trazos a Mano | Trucos Visuales |
|:---:|:---:|:---:|
| <img src="docs/images/tools/deformacion-elastica.gif" width="260" alt="A green blob crouches, jumps and flattens the word BOING when it lands"> | <img src="docs/images/tools/trazos-a-mano.gif" width="260" alt="A hand circles the word gratis, scratches out para siempre and points with an arrow"> | <img src="docs/images/tools/trucos-visuales.gif" width="260" alt="A zipper opens the scene and behind it a glass fills with juice"> |
| Squash and stretch, flags, melting, puppets with pins and bones that reach where you say. | Circles, underlines, arrows, crossings-out, marker and bursts, drawn at that moment around the exact words. | A zipper, a glass or a heart that fills, curtains, breaking, cutting, peeling, and transitions of paint, bars and iris. |
| *"Utiliza la Deformación Elástica para que la caja salte como gelatina"* | *"Utiliza los Trazos a Mano para encerrar el precio y tachar la mentira"* | *"Utiliza los Trucos Visuales para que una cremallera abra la escena"* |

**Every one, with its name.** Say the Spanish name or the one in the code: *"Usa los Movimientos Vivos: que el gato haga cabeceo y salga con desplome"*. They add up: a word can fall (`slam`), shine (`bloom`), be circled (`circle`) and break (`shatter`). `python -m vectorframes moves` lists them with their meaning, and `moves cremallera` tells how to use one. Thirty seconds with all of it: [`examples/motion_reel.py`](examples/motion_reel.py).

<!-- gallery: python docs/images/tools.py gallery -->
#### Movimientos Vivos: entradas
<table>
<tr>
<td align="center"><img src="docs/images/tools/motion/moves-pop.gif" width="136" alt="aparición"><br><b>aparición</b><br><code>pop</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-slam.gif" width="136" alt="impacto"><br><b>impacto</b><br><code>slam</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-drop.gif" width="136" alt="caída"><br><b>caída</b><br><code>drop</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-swoosh.gif" width="136" alt="derrape"><br><b>derrape</b><br><code>swoosh</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-spin-in.gif" width="136" alt="entrada con giro"><br><b>entrada con giro</b><br><code>spin_in</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/moves-unfold.gif" width="136" alt="despliegue"><br><b>despliegue</b><br><code>unfold</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-stretch-in.gif" width="136" alt="encendido"><br><b>encendido</b><br><code>stretch_in</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-roll-in.gif" width="136" alt="entrada rodando"><br><b>entrada rodando</b><br><code>roll_in</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-flip-in.gif" width="136" alt="volteo"><br><b>volteo</b><br><code>flip_in</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-glitch-in.gif" width="136" alt="entrada con glitch"><br><b>entrada con glitch</b><br><code>glitch_in</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/moves-appear.gif" width="136" alt="materialización"><br><b>materialización</b><br><code>appear</code></td>
</tr>
</table>

#### Movimientos Vivos: salidas
<table>
<tr>
<td align="center"><img src="docs/images/tools/motion/moves-leave.gif" width="136" alt="salida veloz"><br><b>salida veloz</b><br><code>leave</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-shrink.gif" width="136" alt="encogimiento"><br><b>encogimiento</b><br><code>shrink</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-topple.gif" width="136" alt="desplome"><br><b>desplome</b><br><code>topple</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-sucked.gif" width="136" alt="succión"><br><b>succión</b><br><code>sucked</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-vanish.gif" width="136" alt="quemarse"><br><b>quemarse</b><br><code>vanish</code></td>
</tr>
</table>

#### Movimientos Vivos: mientras está en pantalla
<table>
<tr>
<td align="center"><img src="docs/images/tools/motion/moves-headbop.gif" width="136" alt="cabeceo"><br><b>cabeceo</b><br><code>headbop</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-bounce.gif" width="136" alt="rebote"><br><b>rebote</b><br><code>bounce</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-heartbeat.gif" width="136" alt="latido"><br><b>latido</b><br><code>heartbeat</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-wiggle.gif" width="136" alt="meneo"><br><b>meneo</b><br><code>wiggle</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-jitter.gif" width="136" alt="stop motion"><br><b>stop motion</b><br><code>jitter</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/moves-rattle.gif" width="136" alt="vibración"><br><b>vibración</b><br><code>rattle</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-breathe.gif" width="136" alt="respiración"><br><b>respiración</b><br><code>breathe</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-float.gif" width="136" alt="flotar"><br><b>flotar</b><br><code>float</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-swing.gif" width="136" alt="colgar"><br><b>colgar</b><br><code>swing</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-rock.gif" width="136" alt="balanceo"><br><b>balanceo</b><br><code>rock</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/moves-spin.gif" width="136" alt="giro continuo"><br><b>giro continuo</b><br><code>spin</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-orbit.gif" width="136" alt="órbita"><br><b>órbita</b><br><code>orbit</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-sway.gif" width="136" alt="vaivén al viento"><br><b>vaivén al viento</b><br><code>sway</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-ripple.gif" width="136" alt="ondulación"><br><b>ondulación</b><br><code>ripple</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-scribble.gif" width="136" alt="trazo vivo"><br><b>trazo vivo</b><br><code>scribble</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/moves-hover3d.gif" width="136" alt="tarjeta flotante"><br><b>tarjeta flotante</b><br><code>hover3d</code></td>
</tr>
</table>

#### Movimientos Vivos: golpes y acentos
<table>
<tr>
<td align="center"><img src="docs/images/tools/motion/moves-punch.gif" width="136" alt="énfasis"><br><b>énfasis</b><br><code>punch</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-tada.gif" width="136" alt="tachán"><br><b>tachán</b><br><code>tada</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-rubber.gif" width="136" alt="elástico"><br><b>elástico</b><br><code>rubber</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-jello.gif" width="136" alt="gelatina"><br><b>gelatina</b><br><code>jello</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-nope.gif" width="136" alt="negación"><br><b>negación</b><br><code>nope</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/moves-hop.gif" width="136" alt="salto"><br><b>salto</b><br><code>hop</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-hit.gif" width="136" alt="golpe"><br><b>golpe</b><br><code>hit</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-shake.gif" width="136" alt="sacudida"><br><b>sacudida</b><br><code>shake</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-tug.gif" width="136" alt="tirón"><br><b>tirón</b><br><code>tug</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-whirl.gif" width="136" alt="remolino"><br><b>remolino</b><br><code>whirl</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/moves-spin3d.gif" width="136" alt="vuelta de moneda"><br><b>vuelta de moneda</b><br><code>spin3d</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-blink.gif" width="136" alt="parpadeo"><br><b>parpadeo</b><br><code>blink</code></td>
<td align="center"><img src="docs/images/tools/motion/moves-flash.gif" width="136" alt="destello"><br><b>destello</b><br><code>flash</code></td>
</tr>
</table>

#### Cámara 3D
<table>
<tr>
<td align="center"><img src="docs/images/tools/motion/camera-layer.gif" width="136" alt="parallax"><br><b>parallax</b><br><code>layer</code></td>
<td align="center"><img src="docs/images/tools/motion/camera-card.gif" width="136" alt="carta de dos caras"><br><b>carta de dos caras</b><br><code>card</code></td>
<td align="center"><img src="docs/images/tools/motion/camera-box.gif" width="136" alt="caja 3D"><br><b>caja 3D</b><br><code>box</code></td>
<td align="center"><img src="docs/images/tools/motion/camera-letters.gif" width="136" alt="letras sólidas"><br><b>letras sólidas</b><br><code>letters</code></td>
<td align="center"><img src="docs/images/tools/motion/camera-floor.gif" width="136" alt="suelo infinito"><br><b>suelo infinito</b><br><code>floor</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/camera-ring.gif" width="136" alt="carrusel"><br><b>carrusel</b><br><code>ring</code></td>
<td align="center"><img src="docs/images/tools/motion/camera-to.gif" width="136" alt="vuelo de cámara"><br><b>vuelo de cámara</b><br><code>to</code></td>
<td align="center"><img src="docs/images/tools/motion/camera-whip.gif" width="136" alt="latigazo"><br><b>latigazo</b><br><code>whip</code></td>
<td align="center"><img src="docs/images/tools/motion/camera-shake.gif" width="136" alt="temblor de cámara"><br><b>temblor de cámara</b><br><code>shake</code></td>
<td align="center"><img src="docs/images/tools/motion/camera-handheld.gif" width="136" alt="cámara en mano"><br><b>cámara en mano</b><br><code>handheld</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/camera-beat.gif" width="136" alt="cámara al ritmo"><br><b>cámara al ritmo</b><br><code>beat</code></td>
<td align="center"><img src="docs/images/tools/motion/camera-sharp.gif" width="136" alt="cambio de foco"><br><b>cambio de foco</b><br><code>sharp</code></td>
</tr>
</table>

#### Shaders
<table>
<tr>
<td align="center"><img src="docs/images/tools/motion/shaders-bloom.gif" width="136" alt="resplandor"><br><b>resplandor</b><br><code>bloom</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-glow.gif" width="136" alt="aura"><br><b>aura</b><br><code>glow</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-neon.gif" width="136" alt="neón"><br><b>neón</b><br><code>neon</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-flicker.gif" width="136" alt="luz que falla"><br><b>luz que falla</b><br><code>flicker</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-relief.gif" width="136" alt="relieve"><br><b>relieve</b><br><code>relief</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/shaders-shine.gif" width="136" alt="brillo que cruza"><br><b>brillo que cruza</b><br><code>Shine</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-extrude.gif" width="136" alt="letras en bloque"><br><b>letras en bloque</b><br><code>extrude</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-flat.gif" width="136" alt="silueta"><br><b>silueta</b><br><code>flat</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-outline.gif" width="136" alt="borde de sticker"><br><b>borde de sticker</b><br><code>outline</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-shadow.gif" width="136" alt="sombra"><br><b>sombra</b><br><code>shadow</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/shaders-chroma.gif" width="136" alt="aberración cromática"><br><b>aberración cromática</b><br><code>chroma</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-glitch.gif" width="136" alt="interferencia"><br><b>interferencia</b><br><code>glitch</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-vhs.gif" width="136" alt="cinta VHS"><br><b>cinta VHS</b><br><code>vhs</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-scanlines.gif" width="136" alt="líneas de pantalla"><br><b>líneas de pantalla</b><br><code>scanlines</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-film.gif" width="136" alt="grano de película"><br><b>grano de película</b><br><code>film</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/shaders-water.gif" width="136" alt="bajo el agua"><br><b>bajo el agua</b><br><code>water</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-heat.gif" width="136" alt="aire caliente"><br><b>aire caliente</b><br><code>heat</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-goo.gif" width="136" alt="gotas que se unen"><br><b>gotas que se unen</b><br><code>goo</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-dissolve.gif" width="136" alt="disolver"><br><b>disolver</b><br><code>dissolve</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-focus.gif" width="136" alt="enfoque"><br><b>enfoque</b><br><code>focus</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/shaders-motion-blur.gif" width="136" alt="desenfoque de movimiento"><br><b>desenfoque de movimiento</b><br><code>motion_blur</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-retimed.gif" width="136" alt="otro tiempo"><br><b>otro tiempo</b><br><code>retimed</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-stepped.gif" width="136" alt="a saltos"><br><b>a saltos</b><br><code>stepped</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-contour.gif" width="136" alt="solo líneas"><br><b>solo líneas</b><br><code>contour</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-zoom-blur.gif" width="136" alt="zoom veloz"><br><b>zoom veloz</b><br><code>zoom_blur</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/shaders-echo.gif" width="136" alt="estela"><br><b>estela</b><br><code>echo</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-delayed.gif" width="136" alt="en cadena"><br><b>en cadena</b><br><code>delayed</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-grade.gif" width="136" alt="cambio de color"><br><b>cambio de color</b><br><code>grade</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-duotone.gif" width="136" alt="dos tintas"><br><b>dos tintas</b><br><code>duotone</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-posterize.gif" width="136" alt="pocos tonos"><br><b>pocos tonos</b><br><code>posterize</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/shaders-vignette.gif" width="136" alt="viñeta"><br><b>viñeta</b><br><code>vignette</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-leak.gif" width="136" alt="fuga de luz"><br><b>fuga de luz</b><br><code>leak</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-matte.gif" width="136" alt="relleno en la forma"><br><b>relleno en la forma</b><br><code>Matte</code></td>
<td align="center"><img src="docs/images/tools/motion/shaders-blend.gif" width="136" alt="mezcla de luz"><br><b>mezcla de luz</b><br><code>Blend</code></td>
</tr>
</table>

#### Deformación Elástica
<table>
<tr>
<td align="center"><img src="docs/images/tools/motion/deform-bend.gif" width="136" alt="doblar"><br><b>doblar</b><br><code>bend</code></td>
<td align="center"><img src="docs/images/tools/motion/deform-wave.gif" width="136" alt="bandera"><br><b>bandera</b><br><code>wave</code></td>
<td align="center"><img src="docs/images/tools/motion/deform-squash.gif" width="136" alt="estirar y aplastar"><br><b>estirar y aplastar</b><br><code>squash</code></td>
<td align="center"><img src="docs/images/tools/motion/deform-lean.gif" width="136" alt="inclinar"><br><b>inclinar</b><br><code>lean</code></td>
<td align="center"><img src="docs/images/tools/motion/deform-taper.gif" width="136" alt="perspectiva"><br><b>perspectiva</b><br><code>taper</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/deform-twist.gif" width="136" alt="torcer"><br><b>torcer</b><br><code>twist</code></td>
<td align="center"><img src="docs/images/tools/motion/deform-bulge.gif" width="136" alt="efecto lupa"><br><b>efecto lupa</b><br><code>bulge</code></td>
<td align="center"><img src="docs/images/tools/motion/deform-pull.gif" width="136" alt="jalar"><br><b>jalar</b><br><code>pull</code></td>
<td align="center"><img src="docs/images/tools/motion/deform-jelly.gif" width="136" alt="flan que frena"><br><b>flan que frena</b><br><code>jelly</code></td>
<td align="center"><img src="docs/images/tools/motion/deform-shock.gif" width="136" alt="onda de choque"><br><b>onda de choque</b><br><code>shock</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/deform-melt.gif" width="136" alt="derretir"><br><b>derretir</b><br><code>melt</code></td>
<td align="center"><img src="docs/images/tools/motion/deform-tremble.gif" width="136" alt="contorno tembloroso"><br><b>contorno tembloroso</b><br><code>tremble</code></td>
<td align="center"><img src="docs/images/tools/motion/deform-tilt.gif" width="136" alt="girar en 3D"><br><b>girar en 3D</b><br><code>tilt</code></td>
<td align="center"><img src="docs/images/tools/motion/deform-cylinder.gif" width="136" alt="etiqueta de lata"><br><b>etiqueta de lata</b><br><code>cylinder</code></td>
<td align="center"><img src="docs/images/tools/motion/deform-ball.gif" width="136" alt="pelota"><br><b>pelota</b><br><code>ball</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/deform-puppet.gif" width="136" alt="títere"><br><b>títere</b><br><code>Puppet</code></td>
<td align="center"><img src="docs/images/tools/motion/deform-rig-turn.gif" width="136" alt="huesos que giran"><br><b>huesos que giran</b><br><code>Rig.turn</code></td>
<td align="center"><img src="docs/images/tools/motion/deform-rig-reach.gif" width="136" alt="huesos que alcanzan"><br><b>huesos que alcanzan</b><br><code>Rig.reach</code></td>
</tr>
</table>

#### Trazos a Mano
<table>
<tr>
<td align="center"><img src="docs/images/tools/motion/strokes-underline.gif" width="136" alt="subrayado"><br><b>subrayado</b><br><code>underline</code></td>
<td align="center"><img src="docs/images/tools/motion/strokes-double.gif" width="136" alt="doble subrayado"><br><b>doble subrayado</b><br><code>double</code></td>
<td align="center"><img src="docs/images/tools/motion/strokes-zigzag.gif" width="136" alt="falta de ortografía"><br><b>falta de ortografía</b><br><code>zigzag</code></td>
<td align="center"><img src="docs/images/tools/motion/strokes-circle.gif" width="136" alt="círculo"><br><b>círculo</b><br><code>circle</code></td>
<td align="center"><img src="docs/images/tools/motion/strokes-box.gif" width="136" alt="recuadro"><br><b>recuadro</b><br><code>box</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/strokes-cross.gif" width="136" alt="equis"><br><b>equis</b><br><code>cross</code></td>
<td align="center"><img src="docs/images/tools/motion/strokes-strike.gif" width="136" alt="tachado"><br><b>tachado</b><br><code>strike</code></td>
<td align="center"><img src="docs/images/tools/motion/strokes-scratch.gif" width="136" alt="garabato"><br><b>garabato</b><br><code>scratch</code></td>
<td align="center"><img src="docs/images/tools/motion/strokes-check.gif" width="136" alt="visto bueno"><br><b>visto bueno</b><br><code>check</code></td>
<td align="center"><img src="docs/images/tools/motion/strokes-burst.gif" width="136" alt="estallido"><br><b>estallido</b><br><code>burst</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/strokes-surprise.gif" width="136" alt="sorpresa"><br><b>sorpresa</b><br><code>surprise</code></td>
<td align="center"><img src="docs/images/tools/motion/strokes-highlight.gif" width="136" alt="marcador"><br><b>marcador</b><br><code>highlight</code></td>
<td align="center"><img src="docs/images/tools/motion/strokes-arrow.gif" width="136" alt="flecha"><br><b>flecha</b><br><code>arrow</code></td>
<td align="center"><img src="docs/images/tools/motion/strokes-scribble.gif" width="136" alt="colorear"><br><b>colorear</b><br><code>scribble</code></td>
<td align="center"><img src="docs/images/tools/motion/strokes-sparkle.gif" width="136" alt="brillitos"><br><b>brillitos</b><br><code>sparkle</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/strokes-ink.gif" width="136" alt="pincel"><br><b>pincel</b><br><code>ink</code></td>
</tr>
</table>

#### Trucos Visuales
<table>
<tr>
<td align="center"><img src="docs/images/tools/motion/tricks-glass.gif" width="136" alt="llenar el vaso"><br><b>llenar el vaso</b><br><code>Glass</code></td>
<td align="center"><img src="docs/images/tools/motion/tricks-liquid.gif" width="136" alt="llenar una forma"><br><b>llenar una forma</b><br><code>Liquid</code></td>
<td align="center"><img src="docs/images/tools/motion/tricks-liquid-letters.gif" width="136" alt="llenar una forma: letras"><br><b>llenar una forma: letras</b><br><code>Liquid</code></td>
<td align="center"><img src="docs/images/tools/motion/tricks-zipper.gif" width="136" alt="cremallera"><br><b>cremallera</b><br><code>zipper</code></td>
<td align="center"><img src="docs/images/tools/motion/tricks-curtains.gif" width="136" alt="telón"><br><b>telón</b><br><code>curtains</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/tricks-slice.gif" width="136" alt="cortar"><br><b>cortar</b><br><code>slice</code></td>
<td align="center"><img src="docs/images/tools/motion/tricks-shatter.gif" width="136" alt="romper"><br><b>romper</b><br><code>shatter</code></td>
<td align="center"><img src="docs/images/tools/motion/tricks-peel.gif" width="136" alt="despegar"><br><b>despegar</b><br><code>peel</code></td>
<td align="center"><img src="docs/images/tools/motion/tricks-scratch.gif" width="136" alt="raspar"><br><b>raspar</b><br><code>scratch</code></td>
<td align="center"><img src="docs/images/tools/motion/tricks-unroll.gif" width="136" alt="desenrollar"><br><b>desenrollar</b><br><code>unroll</code></td>
</tr>
<tr>
<td align="center"><img src="docs/images/tools/motion/tricks-spotlight.gif" width="136" alt="foco"><br><b>foco</b><br><code>spotlight</code></td>
<td align="center"><img src="docs/images/tools/motion/tricks-iris.gif" width="136" alt="iris"><br><b>iris</b><br><code>iris</code></td>
<td align="center"><img src="docs/images/tools/motion/tricks-splash.gif" width="136" alt="ola de pintura"><br><b>ola de pintura</b><br><code>splash</code></td>
<td align="center"><img src="docs/images/tools/motion/tricks-bars.gif" width="136" alt="persianas"><br><b>persianas</b><br><code>bars</code></td>
</tr>
</table>
<!-- end of the gallery -->

The agent finds them in the skill [`vf-motion-fx`](.claude/skills/vf-motion-fx/SKILL.md). Source of the pictures: [`examples/motion.py`](examples/motion.py) and [`examples/tools.py`](examples/tools.py).

### Edición Cinética
*(kinetic editing)* For videos in which something happens in every frame: the background lives, words arrive with weight, the camera jumps to what is said, one scene whips into the next with the blur of a real camera, and every strike is heard because the sound is made from the movement.

<img src="docs/images/tools/edicion-cinetica.gif" width="260" alt="Letters fly in on an arc over sun rays, the whole colour flips and a figure rolls">

> *"Haz el video con la Edición Cinética, que pase algo en cada momento"*

- **Pieces**: five living backgrounds, letters that arrive in five ways, a wall of one word, inflated letters, figures that roll, a mosaic that changes on the beat, punch-ins, flips of colour, and seven joins between scenes.
- **Measured, not guessed**: `dissect mine.mp4 --against reference.mp4` tells how often each one strikes, its longest rest and whether its strikes are heard.

Film of 29 s with all of it: [`examples/kinetic.py`](examples/kinetic.py). How: [`vf-kinetic`](.claude/skills/vf-kinetic/SKILL.md).

### Movimiento Elástico
*(elastic motion)* Anything moves as if it had weight and a temper: it gathers strength before it leaves, stretches along its arc, flattens in the blow, goes past its place and trembles; what hangs from it arrives later. You say where and on which second. It works on texts, images, logos and squares, and fixes no style.

<img src="docs/images/tools/movimiento-elastico.gif" width="260" alt="A rubber character lands, laughs and a shape beside it becomes a star while letters jump into place">

> *"Anímalo con el Movimiento Elástico, que el logo tenga personalidad"*

- **Pieces**: journeys with anticipation and bounce, arms and legs without elbows, tails, hands, eyes, a whole character, one shape that becomes others, letters that enter in six ways, and a liquid transition.
- **Seven tempers**: jolly, rubber, jelly, heavy, nervous, lazy, crisp; or your own with six numbers.

Film of 35 s with all of it: [`examples/elastic.py`](examples/elastic.py). How: [`vf-elastic`](.claude/skills/vf-elastic/SKILL.md).

### Letra Viva
*(living lyrics)* For videos that a song leads: each word is bent until it fills the frame, arrives on its accent and jumps on the beat; people become neon shapes that dance in front of it; each phrase has a world of its own.

<img src="docs/images/tools/letra-viva.gif" width="260" alt="The word RITMO fills a red frame behind a dark shape that dances, and VIVA turns over its colours">

> *"Haz un video de letras con esta canción, usando la Letra Viva"*

- **Pieces**: words in eight shapes that arrive in six ways, syllables in the colour of the voice, flat silhouettes, a body that dances on the beat, a drawn flash, a frame split in two worlds, a sky that jumps from day to night, scribbles, a hand-held camera.
- **Tools**: `song` finds the beats and accents of any audio, `dissect --strikes` shows six frames of each strike of a reference, `render --scenes` repaints one scene, and `render --parts` paints a heavy film scene by scene without running out of memory.

Film of 26 s with all of it: [`examples/lyrics.py`](examples/lyrics.py). How: [`vf-lyrics`](.claude/skills/vf-lyrics/SKILL.md).

### Edición Reportaje
*(reportage editing)* For a voice that tells something that happened: the words appear as they are said and are the layout, things are assembled from pixels, a figure runs up in lights, a search types itself, a frame finds a face, and before the end a wall shows everything that has been seen.

<img src="docs/images/tools/edicion-reportaje.gif" width="260" alt="A search box writes what was asked, goes up, and 20 minutes appears in small lights over a red curve">

> *"Cuenta la polémica de este juego con la Edición Reportaje"*

- **Pieces**: text that the voice writes, pixels, figures in lights, a search, marks with a name, data at the edges, wallpapers that jump, pages that pass, a hand of cards, taut wires, a wall of scenes, and a transition of pixels.
- **Tools**: `voice lines.txt --test` puts each phrase on its second of a song, `song --over film.py --voice voice.wav` mixes the three, `dissect --screen` reads a reference that is a filmed monitor.

Film of 51 s with all of it: [`examples/reportage.py`](examples/reportage.py). How: [`vf-reportage`](.claude/skills/vf-reportage/SKILL.md).

### Anuncio de Producto
*(product ad)* A whole advertisement without a voice: the product is built before your eyes, the old price is crossed out and the new one throws it down, and the brand closes with its offer and its deadline. Everything falls on a song composed for it.

<img src="docs/images/tools/anuncio-de-producto.gif" width="260" alt="A burger is built layer by layer while a price is crossed out and a lower one falls on it">

> *"Haz un reel dinámico con una oferta de mi marca, con el Anuncio de Producto"*

- **Pieces**: a burger in seven layers that flatten when the next one lands, bites that eat a word, a price that falls, notched seals, bands of running words; and the drinks that VectorFrames already had.
- **Sound**: the film composes its own song, and each blow is measured against it so that none is covered.

Film of 19 s with all of it: [`examples/promo.py`](examples/promo.py). How: [`vf-promo`](.claude/skills/vf-promo/SKILL.md).

### ShapeGuys
*(shapes with a personality)* A shape or a thing comes alive with only two eyes, two pupils and two brows; now and then two legs, hardly ever a mouth. For adverts, to present a product, or so that an object tells its own story. They are drawn with the soft colours and the fine chalk of `vector-irasutoya`, and their brows take the colour of each body, a little darker and warmer. The shape of the brows gives each one its character: thick and square, stubborn; thin, refined; hairy, wise.

> *"Usa los ShapeGuys para que una zanahoria y un bolso presenten el producto"*

| Wakes up | Each one is like that | Carrot loves bag | Bad temper |
|---|---|---|---|
| <img src="docs/images/tools/shapeguys-wake.gif" width="190" alt="An orange circle sleeps, wakes up startled and looks around"> | <img src="docs/images/tools/shapeguys-kinds.gif" width="190" alt="Six shapes fly in, each one with its own mood"> | <img src="docs/images/tools/shapeguys-love.gif" width="190" alt="A carrot walks in, falls in love with a handbag, and the handbag leaves"> | <img src="docs/images/tools/shapeguys-temper.gif" width="190" alt="A furious pencil marches in front of a frightened tree and a mushroom"> |

| Eyes and brows are enough | The brows say who it is | They present a product | They dance |
|---|---|---|---|
| <img src="docs/images/tools/shapeguys-moods.gif" width="190" alt="A blue square goes through eight feelings"> | <img src="docs/images/tools/shapeguys-brows.gif" width="190" alt="Six equal orange circles, each one with other brows and another character"> | <img src="docs/images/tools/shapeguys-present.gif" width="190" alt="A bulb and a mug present a gift, which opens its eyes"> | <img src="docs/images/tools/shapeguys-dance.gif" width="190" alt="Nine things with legs dance to the beat"> |

- **What they do**: feel, look at each other, float, fly, hop, walk in six ways, dance, talk without words and turn into another shape. They blink and breathe by themselves.
- **What you choose**: the body, its colours, legs or not, one eye or two, white eyes, square ones or in one tint. Your logo or your product can be one: *"Convierte mi logo en un ShapeGuy"*.
- **40 bodies**, which also answer to their Spanish names:

![The forty bodies of the ShapeGuys with their names](docs/images/tools/shapeguys-bodies.jpg)

- **11 shapes of brow**, each with its character and its way of moving. Every body comes with the ones that suit it, and you can ask for others: *"Ponle cejas peludas a la zanahoria"*.

![The eleven shapes of brow of the ShapeGuys with five moods each](docs/images/tools/shapeguys-brows.jpg)

- **36 moods**, which move the whole body:

![The thirty-six moods of the ShapeGuys with their names](docs/images/tools/shapeguys-moods.jpg)

<img src="docs/images/tools/shapeguys.gif" width="260" alt="A carrot walks in and falls in love with a star, which says no">

Source: [`examples/shapeguys.py`](examples/shapeguys.py). The agent finds them in the skill [`vf-shapeguys`](.claude/skills/vf-shapeguys/SKILL.md).

### Characters
| Personajes Geométricos | Siluetas Articuladas | Mascota Expresiva |
|---|---|---|
| <img src="docs/images/tools/personajes-geometricos.gif" width="260" alt="A woman with curly hair talks to a man with glasses"> | <img src="docs/images/tools/siluetas-articuladas.gif" width="260" alt="Two dark silhouettes in front of a yellow sun"> | <img src="docs/images/tools/mascota-expresiva.gif" width="260" alt="A red blob jumps and laughs"> |
| Clean, bright people with a face: 30 expressions and 15 gestures. They look, talk and react. | Faceless figures in profile that walk, sit, type, push or point. | Any thing with a face: a blob, a logo or a box that jumps, trembles and feels. |
| *"Usa los Personajes Geométricos para que Ana descubra el error"* | *"Usa las Siluetas Articuladas para mostrar el despido"* | *"Convierte el logo en una Mascota Expresiva"* |

#### Elenco Irasutoya
The people of every video, unless you ask for another style: 36 of `vector-irasutoya` who do not share a head or a body. Ask for them by their role, or describe somebody new.

![The boss, the manager, the executive, the strongman, the mother, the grandparents, the children, the baby...](styles/vector-irasutoya/images/roles.jpg)

**Somebody new, from a sentence**: `python -m vectorframes character "una doctora mayor, seria, con el pelo corto rosa y gafas" --variants 6`, and `--take 3 --save Vera` keeps her for any video. Hats, patterns, emblems, uniforms and shoes: [the wardrobe](styles/vector-irasutoya/images/wardrobe.jpg).

**Known people are caricatures**, built from their strongest traits and compared with photographs (`--like`). **Whose face nobody knows** is drawn in dull blue, with a question mark: *"Crea un personaje de un programador desconocido"*.

![A developer, a streamer and a boss whose faces nobody knows](styles/vector-irasutoya/images/unknown.jpg)

| In motion | A raise | The family |
|---|---|---|
| <img src="docs/images/tools/elenco-irasutoya.gif" width="260" alt="An angry bald boss, a strongman, a grandmother with a cane and a baby"> | <img src="styles/vector-irasutoya/images/jefe.gif" width="260" alt="A thin employee asks a fat bald boss for a raise, and the boss burns with anger"> | <img src="styles/vector-irasutoya/images/familia.gif" width="260" alt="A mother with a newborn, a father, two grandparents, a girl and a baby"> |
| *"Usa el elenco de personajes: un jefe malhumorado y un empleado cansado"* | *"Un jefe gordo le niega el aumento a su empleado, con los personajes irasutoya"* | *"Un video sobre dormir a un bebé, con el elenco irasutoya"* |

And to make anybody else: [ten bodies and six ages](styles/vector-irasutoya/images/figures.jpg), and [heads, eyes, brows, noses, wrinkles, jowls and scars](styles/vector-irasutoya/images/features.jpg) that combine freely.
The agent finds them in the skill [`vf-characters`](.claude/skills/vf-characters/SKILL.md).

#### Saved characters
They keep their hair, clothes and colours in every video. Ask for them by their name.

| Makima |
|---|
| <img src="docs/images/tools/makima.gif" width="260" alt="A red-haired woman in a shirt and black tie smiles, thinks and points"> |
| A person of vector-irasutoya, with all its poses, expressions and movements. |
| *"Usa a Makima para presentar el repositorio"* |

### Places
| Escenario en Perspectiva | Naturaleza Viva | Paisaje Píxel |
|---|---|---|
| <img src="docs/images/tools/escenario-en-perspectiva.gif" width="260" alt="A room in perspective with a window, a table and a person"> | <img src="docs/images/tools/naturaleza-viva.gif" width="260" alt="A tree, a pine and a lake between hills"> | <img src="docs/images/tools/paisaje-pixel.gif" width="260" alt="A pixel-art city at sunset"> |
| Rooms, streets and buildings measured in metres, seen by a camera. | Trees, hills, clouds, grass and water that sway. | Pixel-art backgrounds with depth: mountains, city, forest, sea, space and cave. |
| *"Dibuja la oficina con el Escenario en Perspectiva"* | *"Que empiece en un valle con la Naturaleza Viva"* | *"Pon de fondo un Paisaje Píxel de ciudad"* |

### To explain
| Nombres y Globos |
|---|
| <img src="docs/images/tools/nombres-y-globos.gif" width="260" alt="A red blood cell is named with a line, and a platelet speaks"> |
| Nobody has to guess what a little red ball is: a white dot, a line and its name with what it does, that follow it while it moves, and balloons for who speaks. Every video that explains uses it, and `check` says what was left without a name. The balloons are of paper with the name of who speaks (`papel`), and have eight more looks: `nombre`, `ficha`, `sobrio`, `suave`, `color`, `comic`, `manga` and `juego`. |
| *"Usa Nombres y Globos para que se entienda qué es cada cosa"* |

| Gráficos Animados | Pantallas y Terminal | Vista Isométrica |
|---|---|---|
| <img src="docs/images/tools/graficos-animados.gif" width="260" alt="Bars grow for four programming languages"> | <img src="docs/images/tools/pantallas-y-terminal.gif" width="260" alt="A terminal types git push and a phone rises"> | <img src="docs/images/tools/vista-isometrica.gif" width="260" alt="A chip rises from a board and is named"> |
| Bars, lines, shares, gauges, networks with traffic and git histories, true to the numbers. | Phones, windows and a terminal that types. | Solids seen from above that come apart, with measures and names. |
| *"Usa los Gráficos Animados para comparar los lenguajes"* | *"Muestra el comando en Pantallas y Terminal"* | *"Desarma la consola en Vista Isométrica"* |

### Texto Dinámico
*(dynamic text)* What the voice says is the layout of the Short. Each word comes squeezed, lands when it is said, overshoots and pushes its neighbours; one word goes in colour and the figures are large, letter by letter. Every new project with a voice already has it: nobody writes, times or places anything.

<img src="docs/images/tools/texto-dinamico.gif" width="260" alt="Steam se queda con el 30% appears word by word, the figure twice as large">

> *"Hazme un short sobre Steam con Texto Dinámico"*

`CAPTIONS = "dynamic"` in `look.py`, or `dynamic_text(composition, words)` in a film of one file ([`dynamic_text.py`](vectorframes/dynamic_text.py)).

### Text and shapes
| Texto en Piezas | Subtítulos Vivos | Metamorfosis |
|---|---|---|
| <img src="docs/images/tools/texto-en-piezas.gif" width="260" alt="A title falls into place and a figure rolls"> | <img src="docs/images/tools/subtitulos-vivos.gif" width="260" alt="Captions appear word by word"> | <img src="docs/images/tools/metamorfosis.gif" width="260" alt="A star turns into a heart"> |
| Letters, words or lines that move on their own, typing, and figures that roll. | Captions word by word on the voice, with emphasis. Four presets: `bold_pop`, `clean`, `neon` and `kinetic` (small, with the next words dimmed). | One shape turns into another without a cut. |
| *"Anima el título con Texto en Piezas"* | *"Ponle Subtítulos Vivos con las cifras en amarillo"* | *"Usa la Metamorfosis para pasar de la estrella al corazón"* |

### Surface and energy
| Partículas | Hecho a Mano | Texturas de Imprenta | Filtro Dithering |
|---|---|---|---|
| <img src="docs/images/tools/particulas.gif" width="260" alt="Confetti and rays behind a 100 %"> | <img src="docs/images/tools/hecho-a-mano.gif" width="260" alt="The same tree and house, in clean vector and painted by hand"> | <img src="docs/images/tools/texturas-de-imprenta.gif" width="260" alt="Halftone dots, hatching and two inks out of register"> | <img src="docs/images/tools/filtro-dithering.gif" width="260" alt="A landscape becomes big pixels with a woven pattern"> |
| Confetti, sparks, dust, shock waves, rays and snow. | Gouache, cut paper, chalk or a trembling line, only on the elements you choose. | Halftone, hatching, grain and misregistered ink. | The whole video in big pixels and few colours, with its tones woven. For any MP4 or image. |
| *"Usa Partículas cuando llegue al 100 %"* | *"Usa el acabado Hecho a Mano solo en el árbol"* | *"Dale al fondo Texturas de Imprenta"* | *"Termina el video con el Filtro Dithering"* |

### Real things
| Imágenes Reales | Logo Vectorial |
|---|---|
| <img src="docs/images/tools/imagenes-reales.gif" width="260" alt="A picture of a potion and a pixel-art slime"> | <img src="docs/images/tools/logo-vectorial.gif" width="260" alt="The parts of a logo come together"> |
| Screenshots, photographs and sprites inside the video. | A real SVG logo whose parts move, change colour or come apart. |
| *"Usa Imágenes Reales del juego que te adjunto"* | *"Entra con el Logo Vectorial del repositorio"* |

### Sound
| Tool | What it does | How to ask |
|---|---|---|
| **Música Original** | A score composed for the video, in seven moods or written note by note. Synthesized instruments and drums; it announces each rise, stops with the story and steps back under the voice. | *"Usa Música Original, tensa al principio"* |
| **Efectos de Sonido** | 49 synthesized effects, each on the exact word. | *"Usa Efectos de Sonido solo en los golpes"* |

`python -m vectorframes tools` lists the names, and `tools mano-gigante` explains one. The pictures come from [`examples/tools.py`](examples/tools.py), one scene for each tool.

## Styles: ask for a look by its name
A video has its own art direction by default. When you already know the look you want, say its name and any agent finds it in [`styles/`](styles):

> **Usa el estilo pixelbeat para crear un video de** ...
> *(Use the style pixelbeat to make a video about ...)*

Whatever the look, people are of `vector-irasutoya` by default; `vecinos` is used only when you name it.

Two of them, and as many tools as you want, can live in one video: "Mezcla pixelbeat, vector-irasutoya y la mano gigante" keeps sharp scenes and windows of dithered pixels on the same beat.

### vector-irasutoya
Friendly Japanese stock drawings, in vector and moving: wide heads with dot eyes and coral cheeks, striped hair, no black outlines, clear soft colours. For explaining anything with warmth and a straight face.

> **Usa el estilo vector-irasutoya para crear un video de** ...

What it is and what each video decides: [`styles/vector-irasutoya/STYLE.md`](styles/vector-irasutoya/STYLE.md). Our own drawings, inspired by the work of Takashi Mifune ([credits](docs/CREDITS.md)); not affiliated with him.

![Six people, five animals and a robot](styles/vector-irasutoya/images/cast.jpg)

| A bug | A repository gets stars | One more game |
|---|---|---|
| <img src="styles/vector-irasutoya/images/bug.gif" width="260" alt="A programmer finishes and a ladybird walks onto the desk"> | <img src="styles/vector-irasutoya/images/repo.gif" width="260" alt="A boy brings a parcel, opens it and stars come out"> | <img src="styles/vector-irasutoya/images/juego.gif" width="260" alt="A child loses a game at night"> |

**Nobody shares a head or a body**: [bodies and ages](styles/vector-irasutoya/images/figures.jpg), [heads, eyes and wrinkles](styles/vector-irasutoya/images/features.jpg), and [a cast ready by role](#elenco-irasutoya).

**62 expressions, 50 poses with the whole body, 40 cuts of hair** that are also [fringes and backs to combine](styles/vector-irasutoya/images/hair_pieces.jpg), [hands that hold things](styles/vector-irasutoya/images/holds.jpg), [details and signs to add to any face](styles/vector-irasutoya/images/details.jpg), and [things](styles/vector-irasutoya/images/things.jpg) and [places](styles/vector-irasutoya/images/places.jpg) to match.

**They move alive and explain with graphics.** Before a gesture they take impulse, hair and clothes arrive a moment later, and the eyes go to what is being told. You write what happens (`talk`, `say("...", at=1)`, `feel`, `present(card, at=1)`): the gestures, the gaze and the place of the card and of the balloon come alone. Examples: [`irasutoya_solo.py`](examples/gifs/irasutoya_solo.py) and [`irasutoya_explica.py`](examples/gifs/irasutoya_explica.py).

<img src="styles/vector-irasutoya/images/explica.gif" width="300" alt="A girl presents two cards with figures and jumps for joy">

**Animals on four legs**: seven dogs, seven cats, four rabbits and a fox. Each species moves in its own way: `pet("misu", "tuxedo").crouch().jump(1.3, to=905, up=350).sit(2.5).paw(3.6)`. [Everything they do](styles/vector-irasutoya/images/pet_moves.jpg).

![The nineteen breeds](styles/vector-irasutoya/images/pets.jpg)

| Fetch | The cat that supervises the code | A race |
|---|---|---|
| <img src="styles/vector-irasutoya/images/pelota.gif" width="260" alt="A dog runs for a ball and brings it back"> | <img src="styles/vector-irasutoya/images/gato.gif" width="260" alt="A cat jumps onto the desk and pushes a cup to the floor"> | <img src="styles/vector-irasutoya/images/carrera.gif" width="260" alt="A fox, cats, dogs and a rabbit run"> |

**Birds**: grey and white pigeons, crow, gull, eagles, falcon, hawk, sparrow, hens, roosters, chick, ducks and geese. They take off, glide, dive, land on a branch, walk, peck, crow and swim: `bird("paz", "white_pigeon", air=True).fly(800, 1120, at=0.9, until=3.2)`. [Everything they do](styles/vector-irasutoya/images/bird_moves.jpg).

![The nineteen birds](styles/vector-irasutoya/images/birds.jpg)

**Animals of the farm**: cows, pigs and horses, which graze, gallop, rear and sleep. [All of them](styles/vector-irasutoya/images/farm.jpg).

| The farm wakes up | A letter by pigeon | The eagle and the falcon | The pond |
|---|---|---|---|
| <img src="styles/vector-irasutoya/images/granja.gif" width="200" alt="A rooster crows on a fence and a cow, a horse, a pig and a hen wake up"> | <img src="styles/vector-irasutoya/images/palomas.gif" width="200" alt="A white pigeon lands with a letter in its beak"> | <img src="styles/vector-irasutoya/images/aguila.gif" width="200" alt="An eagle glides, a falcon dives and a sparrow watches from a branch"> | <img src="styles/vector-irasutoya/images/estanque.gif" width="200" alt="Two ducks swim, a goose beats its wings and a gull flies over"> |

![The expressions](styles/vector-irasutoya/images/expressions.jpg)

![The poses: they jump, shrink, lean and kneel](styles/vector-irasutoya/images/poses.jpg)

**From every side**: `boss.facing(leo)`, `leo.facing("back", at=3)`. Two who talk look at each other.

![People in three quarters, in profile and from behind](styles/vector-irasutoya/images/turns.jpg)

![Hands that hold](styles/vector-irasutoya/images/holds.jpg)

Faces, hands and signs that belong together:

<img src="styles/vector-irasutoya/images/gestos.gif" width="360" alt="Two people laugh, ponder, wink, plead, feel sick and scratch their head"> <img src="styles/vector-irasutoya/images/objetos.gif" width="360" alt="Two people sing with a microphone, wave a flag, blush, panic and burn with anger">

**They eat**: ramen, rice, soup, onigiri, a burger or a cup, with the hand, the chopsticks and the noodles in their place: `person("ana").eat(ramen("bowl")).fit(1080, 1080)`. [The dishes](styles/vector-irasutoya/images/food.jpg).

<img src="styles/vector-irasutoya/images/ramen.gif" width="360" alt="A girl eats ramen with chopsticks at the counter of a stall">

### pixelbeat
Big pixels, few colours, and **everything on the beat**: each latch, turn, spark and letter falls on the music and has its own sound. Without a voice, and it loops. For how things work, repositories, games and processes.

> **Usa el estilo pixelbeat para crear un video de** ...

<p align="center"><img src="styles/pixelbeat/images/rayos_x.gif" width="360" alt="The shell of a drill turns to glass, and its motor, gears and batteries are cut in half"><br>
<b>Estilo de video: pixelbeat</b> · <i>"Usa el estilo pixelbeat para mostrar qué hay dentro de un taladro: pásale rayos X y corta las piezas por la mitad"</i></p>

What it is and what each video decides: [`styles/pixelbeat/STYLE.md`](styles/pixelbeat/STYLE.md). What was measured in the references: [`docs/research/PULSE.md`](docs/research/PULSE.md).

| How a hard disk works | The head reads the bits | A character |
|---|---|---|
| <img src="styles/pixelbeat/images/disco_spin.gif" width="260" alt="A hard disk opens and its platters turn on the beat"> | <img src="styles/pixelbeat/images/disco_bits.gif" width="260" alt="The head flies over the bits of a track"> | <img src="styles/pixelbeat/images/heart.gif" width="260" alt="A heart with a face beats"> |

**Materials** with their own tones, **solids** that turn, open and come apart, bodies with a face, signs, counters, and a synthesizer in which metal, glass, water and current sound like themselves.

![The materials](styles/pixelbeat/images/materials.png)

**Máquinas** that move as the real ones, ready to use: gears and gearboxes, chains, engines from 1 to 8 cylinders, hydraulic pistons and electric motors. Each tooth, link and explosion can fall on the beat.

> **Usa el estilo pixelbeat para explicar cómo funciona** la caja de cambios de una bicicleta

| Engranajes | Cadena | Motor de cuatro cilindros |
|---|---|---|
| <img src="styles/pixelbeat/images/engranajes.gif" width="260" alt="Four gears push one another"> | <img src="styles/pixelbeat/images/cadena.gif" width="260" alt="A chain runs around two sprockets and a tensioner"> | <img src="styles/pixelbeat/images/motor.gif" width="260" alt="The block of an engine opens in three hits while its pistons fire"> |

**Cortes y Rayos X**: any object opens layer by layer, one per beat, or a scanner turns its shell to glass and then cuts in half what is inside.

> **Usa el estilo pixelbeat y ábrelo por capas al ritmo**, o **pásale rayos X y corta las piezas por la mitad** para ver qué tiene dentro

| Capas al ritmo |
|---|
| <img src="styles/pixelbeat/images/capas.gif" width="260" alt="An electric motor loses its cover and its case, and its coils and magnets get their names"> |

The X-rays are the drill at the [start of this section](#pixelbeat).

Do you want a voice, or another style in pixels? That is the [Filtro Dithering](#surface-and-energy), over any video.

`python -m vectorframes styles` lists the styles. A new one is a folder in `styles/` with `STYLE.md`, `look.py` and its images.

### Vecinos
Painted neighbours: people with big heads, expressive eyes and bodies of every kind, brushed in gouache with ragged edges, in a quiet, warm world.
For stories where somebody lives what is told. What it is and what each video decides: [`styles/vecinos/STYLE.md`](styles/vecinos/STYLE.md).

![Eight neighbours with different bodies and faces](styles/vecinos/images/neighbours.jpg)

| In a vertical short | At night |
|---|---|
| <img src="styles/vecinos/images/short.jpg" width="360" alt="A furious woman and an embarrassed man in the street: Did you update on a Friday?"> | <img src="styles/vecinos/images/market.jpg" width="430" alt="A painted market stall with lanterns"> |

**30 expressions**, by name: `feel("furious")`.

![The thirty expressions](styles/vecinos/images/expressions.jpg)

**Faces by pieces**: twelve eyes, ten irises, seven kinds of lashes, nine brows, ten noses, seven mouths, six blushes and six skulls.

![Every piece of a face](styles/vecinos/images/pieces.jpg)

**Hair in two pieces**: 22 cuts, with ponytails, pigtails and braids, and 13 fringes that combine with any of them: `hair="braid_shoulder", fringe="curtain"`.

![Ponytails, pigtails, braids and fringes](styles/vecinos/images/hair.jpg)

**Eight bodies**, dressed in any clothes.

![The eight bodies](styles/vecinos/images/bodies.jpg)

**They walk, run, sit, jump and dance**, and their feet do not slide: `walk(800).sit(at=3)`. Sources of these and three more in [`examples/gifs`](examples/gifs).

| A stroll | A Friday deploy | The bus |
|---|---|---|
| <img src="styles/vecinos/images/paseo.gif" width="260" alt="Two neighbours stroll and talk"> | <img src="styles/vecinos/images/viernes.gif" width="260" alt="A man publishes on a Friday and gets an error 500"> | <img src="styles/vecinos/images/bus.gif" width="260" alt="A man runs after a bus and misses it"> |

## What is VectorFrames?
VectorFrames is a **video studio that AI agents can run**. You ask for a video in one sentence, for example
*"Make a vertical short in Spanish about this repository"*. An agent then does the whole production: research,
story, script, art direction, storyboard, animation, sound design and the final MP4. It also criticises and corrects its
own work, so you don't have to direct it. The one thing you provide is the voice: a recording made with the generator you
already use (for example Gemini), or a local engine that you configure.

### Why it exists
VectorFrames began inside **VectorAI-Tools**, a tool for improving vector illustrations. Video work kept growing
there until it no longer fit, so it became its own project with one goal: **short-form videos and ads good
enough to compete on TikTok, Reels and Shorts**, made by agents and not by hand in After Effects.

### How a video is made
1. **Request**: you describe the video you want and give the source (a repository, a story, a trending topic).
2. **Research and story**: facts with their sources, then the order in which the viewer discovers them.
3. **Script**: the narration, and what the picture, text, sound and silence will tell instead of the voice.
4. **Voice**: you receive the text and its direction, and send back the audio whenever you can. The work goes on meanwhile.
5. **Art direction**: a visual idea, palette and shapes of its own, proven in rendered styleframes.
6. **Storyboard**: what is seen in every moment, drawn with the final pieces (several moments of each scene).
7. **Animation and sound**, timed on the exact words.
8. **Render**: the 1080×1920 MP4, measured, with a record of how it was made (`production.md`).

Between stages there are four reviews (script, look, storyboard, final). The agent answers specific questions with evidence, lists
defects, corrects them and reviews again. If you want to approve something yourself, say so: `new --ask script,storyboard`
(assisted) or `--mode supervised`.

### What makes it different
- **The voice drives the edit.** Cuts, captions, reveals and sound effects land on the exact word being said.
- **It judges its own work.** A review has to quote the real text or name the real image; a defect forces a correction and
  another round; running out of budget is recorded as unresolved, never as approved. See [`docs/SKILLS.md`](docs/SKILLS.md).
- **The storyboard runs.** It says what is seen in each scene, and also sets the cuts, camera, transitions and text. A scene that
  nobody could draw from its description is rejected.
- **Its own sound engine.** Effects are synthesized on the spot from 49 presets, so there are no sample
  libraries or licences to deal with, and no two repeats sound identical. They are matched in loudness and adapted to phone speakers.
- **Its own music.** Original scores in seven moods, composed in code. They change exactly where the story does, stop when it needs
  silence, and step back under the voice.
- **Deterministic and offline.** The same project always renders the same video. Nothing is downloaded at
  render time, and no cloud AI API is needed.
- **Agent-first.** Every step is a command or a Python file, documented in skills that teach the agent the
  craft: research, storytelling, scriptwriting, art direction, storyboarding, motion, sound and criticism.

## Principles
- **Python is the single source of truth.** Every animated property is evaluated in Python and baked per frame
  (on the global frame grid). The browser runtime only applies values. No GSAP, no CDN, so the preview and the
  HyperFrames render match by construction (measured below).
- **Stdlib-only core** (`dependencies = []`), offline and deterministic. Optional extras: `preview`
  (resvg + Pillow), `asr` (faster-whisper), `media` (ffmpeg), `voice` (edge-tts, tests only).
- No default look (a named style is used only when you ask for it): an undrawn scene is a text note, and nothing is added (sound, camera, effects) that nobody decided.

## Features
| Area | What you get |
|---|---|
| Vector elements | `Rect`, `Ellipse`, `Path`, `Text`, `Group` (nesting, clipping); gradients, blur, strokes that draw themselves; `pixel_art`, `iso_box`, `camera`, `flash` |
| Illustration | a giant jointed hand that handles what is on screen; characters with faces, hands, 30 expressions and 15 gestures; organic outlines with planes of light; perspective rooms, streets and buildings; trees, hills, water; charts, graphs and git histories; particles; a second, painted style of people; 12 eyes, 9 brows, 10 noses, 7 mouths, 6 skulls and 8 bodies to combine, and a warning when two people look alike; handmade finishes (gouache, cut paper, chalk, trembling) on the elements you choose; palettes and shadows computed in OKLab |
| SVG in and out | real logos and drawings become movable elements; any composition is saved as a still or animated SVG (no scripts) |
| Animation (After Effects style) | keyframes with cubic-bezier eases (`snappy`, `punch`, `smooth`, `anticipate`, `back_out`, ...), `wiggle`, `loop` (cycle/pingpong), `pop_in`, `stagger`, `along` a path; 45 ready movements, live shaders, blend modes and soft mattes, deformation of outlines, puppets, bones with inverse kinematics, a 3D camera with depth of field and motion blur |
| Composition | scenes with local time, global overlays (captions, logos), audio track, HyperFrames compiler |
| Audio | conversion between wav/mp3/m4a/aac/ogg/opus/flac, -14 LUFS normalization, intake checks |
| Word timing | one timestamp per word, spelled as the script: Whisper (local model) or an offline forced aligner |
| Kinetic captions | emphasis from the script, 1–3 word pages, hero words, karaoke; presets `bold_pop`, `clean`, `neon` |
| Procedural SFX | Python port of the SFX Studio DSP engine with its 49 presets, sample-exact with the original |
| Sound design | peak-aligned whooshes, risers ending on reveals, rising reward ladders, round-robin variation, panning, ambience, matched loudness, voice ducking |
| Music | one line in the storyboard; harmony, bass, pulse, melody and rhythm from a seed; four intensities per part |
| Videos on the beat | a second engine for shorts without a voice: pixel canvas with solids, soft bodies and dithering, a song in bars and 18 sounds of materials and actions in key, one list of events for picture and sound; `rhythm` measures the synchrony of any video |
| Workflow | `doctor` and `status` guides, `new` scaffold, `read` skills, `look`/`boards`/`review` images, `critique` review rounds, `voice`, `intake`, `lint`, `render` |
| Layout checks | text out of frame, under the platform's interface, too small, colliding or low in contrast |

## Install
```bash
python3 -m vectorframes setup            # from the clone, Python >= 3.10: creates .venv and installs everything below
. .venv/bin/activate                     # Windows: .venv\Scripts\activate
python -m vectorframes doctor            # what is still missing; Node >= 22 is yours to install (HyperFrames lint/render)
python -m vectorframes models install    # optional: Whisper small (~460 MB) from this repo's release, SHA-256 checked
```
`setup` needs no administrator rights. It installs the Python packages, `ffmpeg` (inside the `imageio-ffmpeg` wheel),
`ffprobe` (pinned build from the npm registry, SHA-512 checked) and `edge-tts`. The binaries stay out of git because
each platform needs its own, about 80 MB each. If the system already has ffmpeg or ffprobe, that one is used.

The model download needs access to this private repository (`gh auth login` or `GITHUB_TOKEN`). Without the model,
`intake` uses the offline aligner. HyperFrames runs with its telemetry off.

## Commands
```bash
python -m vectorframes doctor                     # what this machine is missing
python -m vectorframes new my-video --request "video about <repo>" --language es   # projects/my-video/
python -m vectorframes status my-video            # finished stages, next command, skill to read (no name: all projects)
python -m vectorframes export my-video --max-mb 7   # a copy under 7 MB for Google Drive or an upload with a limit (two passes)
python -m vectorframes deliver my-video --where Drive   # the user has it: no later session does it again
python -m vectorframes read vf-storytelling --project my-video   # print a skill and record it (`skills` lists them)
python -m vectorframes check my-video             # what is missing or wrong in the written deliverables
python -m vectorframes critique my-video script   # next review round: script, look, storyboard or final
python -m vectorframes voice my-video             # local voice engine, or the message with the text to record
python -m vectorframes voice my-video --test      # temporary edge-tts voice, for tests only
python -m vectorframes intake my-video            # check the delivered voice-over, write words.json
python -m vectorframes look my-video              # styleframes of look.py -> review/look.png
python -m vectorframes boards my-video            # visual storyboard -> review/boards_*.png
python -m vectorframes safe my-video              # your frames inside TikTok, Reels and Shorts, and which texts they hide (also an MP4 or a picture; --video)
python -m vectorframes styles                     # named looks; `styles vecinos` prints one, `new --style vecinos` starts with it
python -m vectorframes tools                      # named tools; `tools mano-gigante` explains one, `--project my-video` adds it to the brief
python -m vectorframes song song.mp3 --film film.py   # a film that already moves on that song, to change scene by scene
python -m vectorframes dissect film.py             # before rendering: in which seconds nothing happens
python -m vectorframes moves                      # every ready movement, shader, deformation, 3D camera, stroke and trick; `moves zipper` tells how to use one
python -m vectorframes reference a.jfif b.webp     # pictures that you give as a reference: PNGs, one sheet, their colours and what their shadows multiply
python -m vectorframes gif picture.py               # an animated GIF of an illustration, or of a part of a video (--from, --to); `--cover 1.5` when the first frame is empty
python -m vectorframes draw picture.py --of ana    # an illustration on its own: .svg (animated if it moves), .png and a sheet to judge it
python -m vectorframes hooks my-video                     # candidate openings: what is heard by second 3, when the topic is named
python -m vectorframes lessons                            # what past videos taught (projects/LESSONS.md); `add`, `show`
python -m vectorframes preview my-video --from 2 --to 3   # consecutive frames of a range
python -m vectorframes preview my-video --real --at 4.2     # with the lit 3D places painted as in the video
python -m vectorframes review my-video            # movement sheets, one PNG per scene, for the final review
python -m vectorframes build my-video             # projects/my-video/build/index.html (HyperFrames project)
python -m vectorframes lint my-video              # npx hyperframes lint
python -m vectorframes render my-video            # projects/my-video/build/video.mp4, checked with ffprobe
python -m vectorframes render my-video --quality draft   # a quick test: 15 fps and small pixels, 2 to 3 times faster in a pulse video, for drafts only
python -m vectorframes render my-video --dither   # and a second MP4 in big pixels; `dither file.mp4` does it to any video or image
python -m vectorframes preview my-video --beats 8 12   # style pixelbeat: the frames of some beats
python -m vectorframes rhythm video.mp4           # tempo, share of the sounds on the beat, and the seam of the loop, in any video
python -m vectorframes dissect video.mp4 --sheet frames.jpg --fps 6   # how alive any video is: strikes, rests, cuts, loudness, whether each strike is heard, and its frames in order
python -m vectorframes dissect mine.mp4 --against reference.mp4   # the same of both, side by side
python -m vectorframes convert voice.wav voice.m4a --normalize [--start S --duration D]
python -m vectorframes transcribe voice.m4a --script script.txt -o words.json --srt words.srt
python -m vectorframes music list                  # original music composed by the tool: seven moods
python -m vectorframes music set my-video tension  # use one; then `check`, `preview` (an MP3 to listen to) or `render <mood>`
python -m vectorframes music new my-video --like tension   # your own song: chords, melody and drums in song.md
python -m vectorframes music analyze my-video      # figures and a picture of the music; `audition` compares melodies
python -m vectorframes mix my-video                # voice, music and effects into mix.m4a, with its levels
python -m vectorframes sfx list | sfx render cinematic-hit --pitch -2 --seed 5 -o hit.wav
python -m vectorframes models install | list | verify
```
`my-video` can also be the folder. `preview`, `review`, `build`, `lint` and `render` also accept any Python file that
defines `composition` (output in `./build`). `-o` changes the output folder, or gives the name of the .png or the .mp4.

## Examples
- `examples/spot_demo.py` — 6 s brand spot (shapes, bezier pops, staggered text, wiggle).
- `examples/tools.py` — every named tool, one scene each.
- `examples/bighand.py` — the Mano Gigante moves a person, swaps a word, brings a card, taps and flicks.
- `examples/shapeguys.py` — the ShapeGuys in a vertical video of 32 s, with its music and its effects.
- `examples/elastic.py` — why you cannot tickle yourself: 35 s of Movimiento Elástico on the words of a voice.
- `examples/lyrics.py` — an office worker, a boss and a message at six: 26 s of Letra Viva on a song that you give it.
- `examples/reportage.py` — a streamer, an AI and a game that was not out yet: 51 s of Edición Reportaje, a voice over a song that you give it.
- `examples/promo.py` — ÑAMBURGO, an invented brand: a burger with a drink at half price, 19 s of Anuncio de Producto with its own song.
- `examples/kinetic.py` — why Tetris hooks: 29 s of Edición Cinética on the words of a voice, with its sound made from the picture.
- `examples/world.py` — the Globo Terráqueo and the Mapa Animado: a flight, a country, a journey, a place, data and a voyage.
- `examples/chronology.py` — the Línea de Tiempo in its five forms.
- `examples/illustrations/` — a landscape, a night interior and a painted market, animated, saved as SVG with `draw`.
- `examples/places.py`, `examples/place_starter.py` — the lit 3D places with people and a camera, and the smallest one to copy ([why 3D](docs/research/BACKGROUNDS.md)).
- `examples/people.py` — every pose and head of the jointed people, somebody walking, and seated people from above.
- `examples/kit.py` — the ready pieces in one second each: pixel-art landscapes, isometric exploded view, dimension lines, phone, terminal, split text, morphing, textures.
- `examples/pixelai/` — 45 s narrated spot for PixelAI-Tools: 6 scenes cut on narration words, `neon`
  captions, and `sound_design.py` with 37 SFX cues tied to words and cuts (`mix.m4a`). `storyboard.md`
  documents the scenes; `review/` holds the per-scene sheets. `spot_music.py` is the same spot with original music.

## Voice
The final voice is your recording. `voice my-video --test` makes a temporary one with edge-tts (free, online) to try scripts, timing
and drafts; `render` refuses it unless `--quality draft`.

A local engine can also make the final voice, if you configure it. With `VECTORFRAMES_TTS` or `{"tts": "..."}` in `projects/studio.json`, `voice` runs that local command. `{text}` and `{out}` are the paths of the
narration and of the WAV to write; without `{text}` the narration goes to standard input. Example with Piper:
`piper --model es_MX-voice.onnx --output_file {out}`. Nothing is installed or used unless you set it.

## Word timing
- **Whisper (recommended)**: recognized words are matched to the script (exact spelling; unmatched words are
  interpolated). The model runs locally and never downloads on its own (`local_files_only`).
- **Offline aligner** (no model, Python + ffmpeg only): silences are matched to the script's punctuation and
  pauses, then a Viterbi over Spanish phone classes (vowel, sibilant, stop, nasal/liquid) places every word.
- `--backend auto` uses Whisper when its model is installed, otherwise the offline aligner.

## Offline Whisper model
The model is stored as an asset of this repository's `models-v1` release, not in git:
1. Once: *Actions → Publish models → Run workflow* (downloads the pinned revision, verifies SHA-256, publishes).
2. Per machine: `python -m vectorframes models install` (uses `gh` or `GITHUB_TOKEN`), then everything works offline.
   `VECTORFRAMES_MODELS` changes the folder (default `~/.cache/vectorframes/models`).

## Benchmarks (details in [`benchmarks/`](benchmarks/README.md))
| What | Result |
|---|---|
| Offline aligner vs Whisper, real narration (125 words) | median 60 ms, 74 % ≤ 100 ms, 88 % ≤ 200 ms |
| Offline aligner, synthetic speech (espeak-ng) | median 38–72 ms, p90 92–152 ms |
| SFX engine vs original TypeScript engine (49 presets) | max abs error 5·10⁻⁶ (float32 rounding) |
| Python preview vs HyperFrames MP4 | mean MAE 0.009–0.010, max 0.013 |
| Example mix loudness | -14.0 LUFS integrated |

## Repository rules
- **No video files in git** (`*.mp4`, `*.mov`, `*.webm` are ignored): the repository is not video storage.
- Skills are compared with the briefs and cases in [`evaluations/`](evaluations/README.md).
- Tests and lint: `python -m vectorframes test`. Development history: [`docs/DEVELOPMENT_LOG.md`](docs/DEVELOPMENT_LOG.md);
  next steps: [`docs/ROADMAP.md`](docs/ROADMAP.md).

## License
Private repository; no license granted. Bundled model weights (release asset) are MIT (OpenAI Whisper,
converted by Systran). The SFX presets and DSP design come from the author's SFX Studio project.
