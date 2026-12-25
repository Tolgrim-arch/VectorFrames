"""Ready-made places, each one in the five moments of the day: `scenery("console-shop", "night")`. Every new place goes here, with its five moments looked at (skill vf-places)."""

from __future__ import annotations

import unicodedata
from collections.abc import Callable

from vectorframes.places import Light, Place
from vectorframes.scenery.city import old_street, shibuya, tokyo_street
from vectorframes.scenery.clothes import clothes_inside, clothes_shop
from vectorframes.scenery.console_shop import console_shop
from vectorframes.scenery.desert import desert, desert_road
from vectorframes.scenery.food import ramen_inside, sushi, sushi_inside
from vectorframes.scenery.hospital import consultation, hospital, hospital_reception, surgery
from vectorframes.scenery.japanese_house import bathroom, bedroom, dining_room, entrance, kitchen
from vectorframes.scenery.laboratory import lab_inside, laboratory
from vectorframes.scenery.nature import campfire, forest, forest_inside, forest_river
from vectorframes.scenery.noodle_stall import noodle_stall
from vectorframes.scenery.play import gamer_room, server_room, studio_office
from vectorframes.scenery.police import police_inside, police_station
from vectorframes.scenery.school import classroom, school, school_corridor
from vectorframes.scenery.sea import coast, fishing_harbour
from vectorframes.scenery.shops import cafe, cafe_inside, convenience_inside, convenience_store
from vectorframes.scenery.studio import news_set
from vectorframes.scenery.temple import festival, temple, temple_bridge
from vectorframes.scenery.town import park, quiet_street
from vectorframes.scenery.train import moving_train, train_inside, train_station
from vectorframes.scenery.works import factory, factory_inside, fire_inside, fire_station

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
    "cafe": (cafe, ("cafeteria", "cafe por fuera", "coffee shop", "kissaten"), "a café of a corner: a hatch where somebody sells coffee over a counter, an awning, a table on the pavement"),
    "cafe-inside": (cafe_inside, ("interior de la cafeteria", "interior de cafeteria", "barra de cafe", "inside the cafe"), "inside the café: who sells is behind the counter, between the cakes, the machine and the boards with the prices"),
    "convenience-store": (convenience_store, ("tienda de conveniencia", "konbini", "minimarket"), "a convenience store of the neighbourhood, all glass and light, with its bins, flags and coloured band"),
    "convenience-inside": (convenience_inside, ("interior de la tienda de conveniencia", "interior de tienda de conveniencia", "interior del konbini", "inside the convenience store"), "inside the convenience store: the till with its hot case, shelves of sweets and the wall of drinks"),
    "news-set": (news_set, ("set de noticias", "noticiero", "plato de noticias", "estudio de noticias", "news studio", "news"), "the set of a Japanese news programme: the desk, screens, spotlights and a camera, with the city behind a great window"),
    "laboratory": (laboratory, ("laboratorio", "instituto", "lab"), "a laboratory from its garden: glass, a dome on the roof and its lit rooms"),
    "lab-inside": (lab_inside, ("interior del laboratorio", "laboratorio por dentro", "inside the laboratory"), "inside the laboratory: a bench with flasks and a microscope, a board of formulas and a tank where a plant grows"),
    "hospital": (hospital, ("hospital por fuera", "clinica"), "a hospital from the street, with its entrance, an ambulance and a tree in blossom"),
    "hospital-reception": (hospital_reception, ("recepcion del hospital", "pasillo del hospital", "pasillo de recepcion", "interior del hospital", "hospital corridor"), "the reception of the hospital and its long corridor, with doors, benches and lines on the floor to follow"),
    "surgery": (surgery, ("sala de cirugia", "quirofano", "sala de operaciones", "operating room"), "an operating theatre: the table under its great lamp, machines that beat and lit plates"),
    "consultation": (consultation, ("consulta medica", "consultorio", "sala de consulta", "sala de conversacion con medico", "doctor's office"), "the room where a doctor talks with somebody: the desk, the bed behind its curtain, the letters for the eyes"),
    "desert": (desert, ("desierto", "dunas", "dunes", "desierto con cactus"), "dunes under a wide sky, with giant cacti, rocks and the skull of a cow"),
    "desert-road": (desert_road, ("carretera del desierto", "carretera en el desierto", "ruta del desierto", "carretera", "desert highway"), "a straight road through dry land that goes to the horizon between poles, with mesas behind"),
    "police-station": (police_station, ("estacion de policia", "comisaria", "policia", "koban"), "a police station from the street, with its patrol car, its red lamps and its board of notices"),
    "police-inside": (police_inside, ("interior de la estacion de policia", "interior de la comisaria", "comisaria por dentro", "inside the police station"), "inside the police station: the counter, desks, a case joined by a red thread and the bars of a cell"),
    "fire-station": (fire_station, ("estacion de bomberos", "cuartel de bomberos", "bomberos", "parque de bomberos", "firehouse"), "a fire station with its two great doors, an engine inside and the tower of the bell"),
    "fire-inside": (fire_inside, ("estacion de bomberos por dentro", "interior de los bomberos", "garaje de bomberos"), "inside the fire station: the engine, the pole, the coats and helmets in their lockers"),
    "factory": (factory, ("fabrica", "fabrica por fuera", "planta industrial"), "a factory of brick with its roof like a saw, chimneys that smoke, tanks and a forklift"),
    "factory-inside": (factory_inside, ("fabrica por dentro", "interior de la fabrica", "linea de montaje", "assembly line"), "inside the factory: belts that never stop, robot arms, great wheels and tanks"),
    "forest": (forest, ("bosque", "entrada del bosque", "woods"), "the edge of a wood of firs with its path, a signpost with a lantern and mountains behind"),
    "forest-inside": (forest_inside, ("dentro del bosque", "interior del bosque", "bosque por dentro"), "inside the wood: great trunks, ferns, mushrooms and a fallen tree; fireflies at night"),
    "forest-river": (forest_river, ("rio en el bosque", "rio", "arroyo", "river", "stream"), "a river that runs between stones in the wood, with a little bridge"),
    "campfire": (campfire, ("fogata", "fogata en el bosque", "campamento", "camping", "bonfire"), "a clearing in the wood with a fire, a pot over it, a tent and trunks to sit on"),
    "coast": (coast, ("zona costera", "costa", "playa", "beach", "seaside"), "a beach with its jetty of wood, a parasol, a small boat, and a lighthouse on the cape"),
    "fishing-harbour": (fishing_harbour, ("zona de pesca", "puerto pesquero", "puerto", "muelle", "fishing harbor", "harbour"), "a harbour of fishermen: boats tied to the quay, the market with its boxes of fish, nets and gulls"),
    "quiet-street": (quiet_street, ("barrio tranquilo", "barrio residencial", "barrio", "suburb", "neighbourhood"), "a quiet street between houses with gardens, poles with wires, a mirror on the corner and a cat"),
    "park": (park, ("parque", "plaza de juegos", "playground"), "a park with its path, a swing, a slide, a fountain and the city behind the trees"),
    "ramen-inside": (ramen_inside, ("ramen por dentro", "local de ramen", "restaurante de ramen", "ramen shop"), "inside a ramen shop: the red counter with its stools, the pots with steam, the names of the dishes and the machine of tickets"),
    "sushi": (sushi, ("local de sushi", "restaurante de sushi", "sushi por fuera", "sushi bar"), "a sushi bar of wood and tiles seen from the street, with its curtain, its lanterns and the fish at the hatch"),
    "sushi-inside": (sushi_inside, ("sushi por dentro", "barra de sushi", "kaiten sushi"), "inside the sushi bar: the belt carries its plates for ever, the case of fish and a panel of waves"),
    "clothes-shop": (clothes_shop, ("tienda de ropa", "boutique", "clothing store"), "a shop of clothes seen from the street, with dressed mannequins behind its window"),
    "clothes-inside": (clothes_inside, ("tienda de ropa por dentro", "interior de la tienda de ropa"), "inside the shop of clothes: rails, folded clothes, the till and the fitting rooms"),
    "gamer-room": (gamer_room, ("habitacion de un jugador", "habitacion gamer", "cuarto gamer", "pieza gamer", "player's room"), "the room of somebody who plays: two screens, an arcade machine, toys, posters and strips of light"),
    "studio-office": (studio_office, ("oficina de un estudio", "estudio de videojuegos", "oficina", "game studio", "office"), "the office of a studio that makes games: desks with screens, the plan on a board, brick and great windows"),
    "server-room": (server_room, ("sala de servidores", "centro de datos", "data center", "servidores"), "a corridor between two walls of servers, with their small lights and coloured cables"),
    "school": (school, ("escuela japonesa", "escuela", "colegio", "japanese school"), "a Japanese school from its gate, with its clock, the yard of sand and cherry trees in blossom"),
    "classroom": (classroom, ("salon de clases", "aula", "sala de clases"), "a classroom that looks at the green board, with the desks of the pupils and the windows on the left"),
    "school-corridor": (school_corridor, ("pasillo de la escuela", "pasillo de escuela", "school hallway"), "the corridor of the school: windows on one side, the doors of the classrooms on the other"),
}


GROUPS: dict[str, tuple[str, ...]] = {                                            # as they are listed and shown, with the name that the user reads
    "Casa japonesa": ("dining-room", "kitchen", "bedroom", "bathroom", "entrance"),
    "Tren": ("train-station", "train", "moving-train"),
    "Templo y festival": ("temple", "temple-bridge", "festival"),
    "Escuela": ("school", "classroom", "school-corridor"),
    "Videojuegos y tecnología": ("gamer-room", "studio-office", "server-room"),
    "Calles": ("shibuya", "tokyo-street", "old-street", "quiet-street", "park"),
    "Tiendas y puestos": ("cafe", "cafe-inside", "convenience-store", "convenience-inside", "clothes-shop", "clothes-inside", "console-shop"),
    "Comida": ("noodle-stall", "ramen-inside", "sushi", "sushi-inside"),
    "Bosque": ("forest", "forest-inside", "forest-river", "campfire"),
    "Mar": ("coast", "fishing-harbour"),
    "Fábrica": ("factory", "factory-inside"),
    "Noticias": ("news-set",),
    "Laboratorio": ("laboratory", "lab-inside"),
    "Hospital": ("hospital", "hospital-reception", "surgery", "consultation"),
    "Desierto": ("desert", "desert-road"),
    "Policía": ("police-station", "police-inside"),
    "Bomberos": ("fire-station", "fire-inside"),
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
            place = build(light)
            place.again = (build, len(place.sheets), len(place.pieces), len(place.lamps), len(place.things))       # so that a change of light in the middle of a scene can build it again: see spectacle.relit
            return place
    raise ValueError(f"no place {name!r}: there are {', '.join(SCENERY)}. To make another, read the skill vf-places")


__all__ = ["GROUPS", "SCENERY", "listed", "scenery"]
