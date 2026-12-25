"""Destruction in ready places: an explosion that throws the title, a fire that burns it, an earthquake that brings it down, a studio that collapses, smoke among servers, and everything at once under a storm.
    python -m vectorframes preview examples/destruction.py --count 12   # slow: the lit places in vector
    python examples/destruction.py                                      # its sound; then
    python -m vectorframes render examples/destruction.py out.mp4"""

from pathlib import Path as File

from vectorframes import Audio, Composition, Group, Rect, Scene, Text, keys
from vectorframes.destruction import Destruction, smoky_light
from vectorframes.irasuto import Irasuto
from vectorframes.places import Camera
from vectorframes.scenery import scenery
from vectorframes.weather import weather

INK, PAPER = "#22304a", "#fff6e2"
scenes, sounds = [], []


def ana(before, after, at, pose="clasp"):
    """She was calm, and then it happens."""
    return Irasuto("ana", hair="ponytail", top="hoodie", top_color="#f2b84f", finish="soft_chalk").feel(before).feel(after, at=at).pose(pose, at=at)


def title(id, text, y=300, x=540):
    wide = 62 * len(text) + 90
    return Group(id, x=x, y=y, children=[Rect(f"{id}_p", w=wide, h=150, r=30, fill=PAPER), Text(f"{id}_t", text=text, x=0, y=0, size=92, fill=INK, weight=900)])


def show(slug, dur, elements, *heard):
    scenes.append(Scene(slug, dur, background="#000000", elements=elements))
    sounds.append(heard)


walk = lambda dur, far=1.07: Camera(zoom=keys((0, 1), (dur, far, "smooth")))

D = 4.2
boom = Destruction().explosion(1.0, (0.9, 7.0), size=1.15).breaks(title("t", "Explosión"), 1.05)
street = scenery("tokyo-street", "night").stand(ana("happy", "surprised", 1.05, "cheeks"), "street", tall=1.5)
show("explosion", D, boom.over(street, D, walk(D)), boom)

D = 4.4
burn = Destruction(seed=2).fire(0.5, (-0.6, 5.5), w=1.3, h=1.9).burns(title("t", "Incendio"), 1.5, dur=2.0)
shop = scenery("console-shop", smoky_light("afternoon"))
show("incendio", D, burn.over(shop.stand(ana("surprised", "panicked", 0.8), next(iter(shop.spots)), tall=1.5), D, walk(D)), burn)

quake = Destruction(seed=3).earthquake(0.7, 2.2).debris(1.3).breaks(title("t", "Terremoto"), 1.7)
lane = scenery("old-street", "noon").stand(ana("neutral", "scared", 0.8), "street", tall=1.5)
show("terremoto", D, quake.over(lane, D), quake)

fall = Destruction(seed=4).cracks(0.6, wall=(540, 640), reach=1.3).cracks(1.0).debris(1.1, until=2.8, n=22).breaks(title("t", "Derrumbe"), 1.5)
studio = scenery("studio-office", "afternoon")
show("derrumbe", D, fall.over(studio.stand(ana("worried", "crying", 1.3), next(iter(studio.spots)), tall=1.5), D, walk(D)), fall)

fumes = Destruction(seed=5).smoke(None, (-0.75, 5.6), w=0.4, h=2.6).fire(1.0, (0.75, 5.0), w=0.7, h=0.9)
servers = scenery("server-room", "night")
show("humo", 3.6, [*fumes.over(servers.stand(ana("worried", "panicked", 1.1, "cheeks"), next(iter(servers.spots)), tall=1.5), 3.6, walk(3.6)), title("t", "Humo")], fumes)

D = 5.0
sky = weather("storm", "afternoon", strikes=(0.5, 3.6))
end = Destruction(seed=6).earthquake(0.9, 3.0, power=0.8).explosion(1.4, (-1.0, 8.5), size=1.3).explosion(2.3, (1.1, 6.6), size=0.9).fire(1.7, (-1.0, 8.5), w=1.6, h=2.0).breaks(title("t", "Todo a la vez"), 1.45)
lane = scenery("old-street", sky.light).stand(ana("worried", "panicked", 0.9, "cheeks"), "street", tall=1.5)
show("todo", D, end.over(lane, D, sky=sky), sky, end)

composition = Composition(scenes=scenes)


def sound(out):
    from vectorframes.sound import SoundDesign

    design, t = SoundDesign(composition.duration), 0.0
    for s, heard in zip(scenes, sounds, strict=True):
        for x in heard:
            x.sound(design, t, s.duration)
        t += s.duration
    design.export(out)


track = File(__file__).parent / "build" / "destruction.m4a"                   # build/ stays out of git
if track.exists():
    composition.audio = Audio(str(track))
if __name__ == "__main__":
    track.parent.mkdir(exist_ok=True)
    sound(str(track))
