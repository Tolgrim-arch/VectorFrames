"""The great events over ready places and over a flat scene: an eclipse, zero gravity, a meteorite, a volcano, a tsunami, and a word that a meteorite breaks.
    python -m vectorframes preview examples/spectacle.py --count 12     # slow: the lit places in vector
    python examples/spectacle.py                                        # its sound; then
    python -m vectorframes render examples/spectacle.py -o out.mp4"""

from pathlib import Path as File

from vectorframes import Audio, Composition, Group, Rect, Scene, Text, keys
from vectorframes.irasuto import Irasuto
from vectorframes.places import Camera
from vectorframes.scenery import scenery
from vectorframes.spectacle import spectacle

INK, PAPER = "#22304a", "#fff6e2"
scenes, events = [], []


def ana(mood, pose="rest", **where):
    return Irasuto("ana", **where, hair="ponytail", top="hoodie", top_color="#f2b84f", finish="soft_chalk").feel(mood).pose(pose)


def title(id, text, y=1640, x=540):
    wide = 60 * len(text) + 90
    return Group(id, x=x, y=y, children=[Rect(f"{id}_p", w=wide, h=150, r=30, fill=PAPER), Text(f"{id}_t", text=text, x=0, y=0, size=92, fill=INK, weight=900)])


def show(slug, e, dur, elements):
    scenes.append(Scene(slug, dur, background="#000000", elements=elements))
    events.append(e)


e = spectacle("meteor", "morning", at=1.5)
town = scenery("quiet-street", e.light).stand(ana("surprised"), "street", tall=1.5)
show("meteorito", e, 4.4, [*e.over(town, 4.4), title("t", "Meteorito")])

e = spectacle("eclipse", "noon", at=1.7, last=2.0)
dunes = scenery("desert", e.light).stand(ana("surprised", "point_up"), "sand", tall=1.5)
show("eclipse", e, 5.0, [*e.over(dunes, 5.0), title("t", "Eclipse")])

e = spectacle("zero-gravity", "night", at=0.7, until=3.6)
room = scenery("gamer-room", e.light).stand(ana("surprised"), "floor", tall=1.5)
show("gravedad", e, 5.0, [*e.over(room, 5.0, Camera(zoom=keys((0, 1), (5, 1.06, "smooth")))), e.lift(title("t", "Gravedad cero"))])

e = spectacle("volcano", "afternoon", at=1.3)
coast = scenery("coast", e.light).stand(ana("scared", "clasp"), "sand", tall=1.5)
show("volcan", e, 5.4, [*e.over(coast, 5.4), title("t", "Volcán")])

e = spectacle("tsunami", "morning", at=2.4)
street = scenery("tokyo-street", e.light).stand(ana("panicked", "cheeks"), "street", tall=1.5)
show("tsunami", e, 4.6, [*e.over(street, 4.6), title("t", "Tsunami")])

e = spectacle("meteor", "night", at=1.3).smash(title("t", "Exclusivo", 760))
ground = Rect("ground", x=540, y=1660, w=1080, h=520, fill="#8a6f8f")
hero = ana("surprised", x=540, y=1560, size=0.8).element(3.4)
show("palabra", e, 3.4, e.around(3.4, ground, hero, floor=1400))

composition = Composition(scenes=scenes)


def sound(out):
    from vectorframes.sound import SoundDesign

    design, t = SoundDesign(composition.duration), 0.0
    for s, event in zip(scenes, events, strict=True):
        event.sound(design, t, s.duration)
        t += s.duration
    design.export(out)


track = File(__file__).parent / "build" / "spectacle.m4a"                     # build/ stays out of git
if track.exists():
    composition.audio = Audio(str(track))
if __name__ == "__main__":
    track.parent.mkdir(exist_ok=True)
    sound(str(track))
