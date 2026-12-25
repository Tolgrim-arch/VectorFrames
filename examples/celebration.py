"""Celebration and money over ready places and over a flat scene: confetti, fireworks that write a figure, coins, a price that becomes coins, banknotes, fireworks behind a window, a party.
    python -m vectorframes preview examples/celebration.py --count 12   # slow: the lit places in vector
    python examples/celebration.py                                      # its sound; then
    python -m vectorframes render examples/celebration.py -o out.mp4"""

from pathlib import Path as File

from vectorframes import Audio, Composition, Group, Rect, Scene, Text, keys
from vectorframes.celebration import celebration
from vectorframes.irasuto import Irasuto
from vectorframes.places import Camera
from vectorframes.scenery import scenery

INK, PAPER = "#22304a", "#fff6e2"
scenes, parties = [], []


def ana(mood="happy", pose="wave", **kw):
    return Irasuto("ana", hair="ponytail", top="hoodie", top_color="#f2b84f", finish="soft_chalk", **kw).feel(mood).pose(pose)


def title(id, text, y=300, x=540, size=92):
    wide = size * 0.67 * len(text) + 90
    return Group(id, x=x, y=y, children=[Rect(f"{id}_p", w=wide, h=1.63 * size, r=30, fill=PAPER), Text(f"{id}_t", text=text, x=0, y=0, size=size, fill=INK, weight=900)])


def show(slug, party, dur, elements):
    scenes.append(Scene(slug, dur, background="#000000", elements=elements))
    parties.append(party)


near = lambda d: Camera(zoom=keys((0, 1), (d, 1.06, "smooth")))

D = 4.0
c = celebration("confetti", "morning", shots=(0.5,)).reveal(title("t", "¡Lanzamiento!"), at=0.5)
shop = scenery("console-shop", c.light).stand(ana(), "door", tall=1.5)
show("confeti", c, D, c.over(shop, D, near(D)))

D = 5.4
c = celebration("fireworks", "night", shots=(0.8, 1.5, 2.1, 5.0)).write("10M", at=2.9, y=440)
street = scenery("tokyo-street", c.light).stand(ana("surprised"), "street", tall=1.5)
show("fuegos", c, D, c.over(street, D, Camera(zoom=keys((0, 1.05), (D, 1, "smooth")))))

D = 4.4
c = celebration("coins", "morning", at=0.2, strength=0.9)
park = scenery("park", c.light)
park.stand(ana(), next(iter(park.spots)), tall=1.5)
show("monedas", c, D, c.over(park, D, near(D)))

D = 3.6
c = celebration("coins", "noon", at=1.2, strength=0.5).burst(title("t", "$1.999", 560, size=150), at=1.2)
show("precio", c, D, c.around(D, ana("greedy", x=540, y=1560, size=1.0).element(D), floor=1560))

D = 4.0
c = celebration("bills", "afternoon")
stall = scenery("noodle-stall", c.light).stand(ana(), "guest", tall=1.5)
show("billetes", c, D, c.over(stall, D, near(D)))

D = 4.0
c = celebration("party", "night", shots=(0.4, 1.3, 2.2, 3.0))
coast = scenery("coast", c.light)
coast.stand(ana(), next(iter(coast.spots)), tall=1.5)
show("fiesta", c, D, c.over(coast, D, near(D)))

composition = Composition(scenes=scenes)


def sound(out):
    from vectorframes.sound import SoundDesign

    design, t = SoundDesign(composition.duration), 0.0
    for s, party in zip(scenes, parties, strict=True):
        party.sound(design, t, s.duration)
        t += s.duration
    design.export(out)


track = File(__file__).parent / "build" / "celebration.m4a"                   # build/ stays out of git
if track.exists():
    composition.audio = Audio(str(track))
if __name__ == "__main__":
    track.parent.mkdir(exist_ok=True)
    sound(str(track))
