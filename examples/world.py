"""Six uses of the map and the globe: a flight around the world, a country in its continent, a journey by train, a place found, sizes compared and a voyage.
    python -m vectorframes preview examples/world.py --count 18"""

from vectorframes import Composition, Globe, Scene, Text, WorldMap

INK, PAPER, RED, GOLD, NIGHT = "#22304a", "#f7f3ea", "#d9553f", "#f2c14e", "#101b33"


def title(id, text, y=330, size=100, fill=PAPER, **kw):
    return Text(id, text=text, x=540, y=y, size=size, fill=fill, weight=900, **kw)


# 1. The globe turns with the plane and shows both ends of a flight that no flat map draws well. The figure comes from geo.km("Santiago", "Tokio").
flight = Globe("fly", r=410, y=1010, tilt=-8).route(["Santiago", "Tokio"], at=0.4, dur=2.6, size=1.3)
s1 = Scene("flight", 3.6, background=NIGHT).add(title("f1", "17 230 km"), title("f2", "en línea recta", 440, 60, "#9fb4cf"), flight.element(3.6))

# 2. From the whole world to one country.
chile = WorldMap("chile", view="América", colors="day").country("Chile", at=0.4, label=True).fly("Chile", at=1.2, dur=1.3)
s2 = Scene("country", 3.4).add(chile.element(3.4))

# 3. A journey with stops on paper.
train = WorldMap("train", colors="paper", scale=1.2).route(["Lisboa", "Madrid", "París", "Berlín"], at=0.3, dur=3.2, vehicle="train", how="curve", style="dashed", fill="#a8352a")
s3 = Scene("journey", 4.2).add(train.element(4.2))

# 4. Somewhere in the world: the ball spins fast, stops and comes closer.
where = Globe("where", r=440, y=960, view="África", colors="night").fly("Japón", at=0.3, dur=1.9, zoom=2.4, laps=1).country("Japón", at=2.1).pin("Kioto", at=2.4, fill=RED, side="left")
s4 = Scene("place", 3.8, background="#0a1224").add(where.element(3.8))

# 5. Data that keeps the true size of each country (millions of km2).
AREA = {"Brasil": 8.5, "Argentina": 2.8, "Perú": 1.3, "Colombia": 1.1, "Bolivia": 1.1}
sizes = WorldMap("sizes", y=1060, h=1720, view="América del Sur", projection="equal").data(AREA, at=0.4, step=0.3, label=lambda v: f"{v:g}".replace(".", ","), lift=10)
s5 = Scene("data", 3.4, background=PAPER).add(title("d1", "Millones de km²", 110, 90, INK), sizes.element(3.4))

# 6. A ship goes around: the points without a name bend its way.
ship = WorldMap("ship", colors="earth", zoom=0.95, scale=1.15).route(["Cádiz, España", (-13, 30), (-17, 25), (-42, 17), "Santo Domingo", (-85.5, 21.8), "Veracruz"], at=0.3, dur=3.0, vehicle="ship", how="curve", style="dotted", pause=0, labels=["Cádiz", "", "", "", "Santo Domingo", "", "Veracruz"])
s6 = Scene("voyage", 4.0).add(ship.element(4.0))

composition = Composition(scenes=[s1, s2, s3, s4, s5, s6])
