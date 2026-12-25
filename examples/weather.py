"""The weather over ready places and over a flat scene: rain, a storm, a tornado that takes the title away, heat, a sandstorm, and rain on the glass.
    python -m vectorframes preview examples/weather.py --count 12       # slow: the lit places in vector
    python examples/weather.py                                          # its sound; then
    python -m vectorframes render examples/weather.py -o out.mp4"""

from pathlib import Path as File

from vectorframes import Audio, Composition, Group, Rect, Scene, Text, keys
from vectorframes.irasuto import Irasuto
from vectorframes.places import Camera
from vectorframes.scenery import scenery
from vectorframes.weather import glass_rain, weather
from vectorframes.weather_dry import tumbleweed

INK, PAPER = "#22304a", "#fff6e2"
scenes, skies = [], []


def ana(mood, pose):
    return Irasuto("ana", hair="ponytail", top="hoodie", top_color="#f2b84f", finish="soft_chalk").feel(mood).pose(pose)


def title(id, text, y=300, x=540):
    wide = 62 * len(text) + 90
    return Group(id, x=x, y=y, children=[Rect(f"{id}_p", w=wide, h=150, r=30, fill=PAPER), Text(f"{id}_t", text=text, x=0, y=0, size=92, fill=INK, weight=900)])


def show(slug, w, dur, elements):
    scenes.append(Scene(slug, dur, background="#000000", elements=elements))
    skies.append(w)


D = 4.0
w = weather("rain", "afternoon")
stall = scenery("noodle-stall", w.light).stand(ana("happy", "wave"), "guest", tall=1.5)
show("lluvia", w, D, [*w.over(stall, D, Camera(zoom=keys((0, 1), (D, 1.06, "smooth")))), title("t", "Lluvia")])

w = weather("storm", "night", strikes=(1.0, 3.0))
street = scenery("tokyo-street", w.light).stand(ana("scared", "clasp"), "street", tall=1.5)
show("tormenta", w, D, [*w.over(street, D), title("t", "Tormenta")])

w = weather("tornado", "afternoon").take(title("t", "Tornado", 420), at=1.5, dur=2.3)
road = scenery("desert-road", w.light).stand(ana("panicked", "cheeks"), "roadside", tall=1.5)
show("tornado", w, D + 0.6, w.over(road, D + 0.6))

w = weather("heat", "noon")
dunes = scenery("desert", w.light).stand(ana("exhausted", "scratch_head"), "sand", tall=1.5)
show("calor", w, D, [*w.over(dunes, D), tumbleweed("weed", at=0.6, dur=3.0, y=1690), title("t", "Calor", 680, 300)])

w = weather("sandstorm", "afternoon")
dunes = scenery("desert", w.light).stand(ana("scared", "clasp"), "sand", tall=1.5)
show("arena", w, D, [*w.over(dunes, D), title("t", "Arena")])

w = weather("rain", "night", strength=0.8)
lane = scenery("old-street", w.light)
show("cristal", w, D, [*w.over(lane, D), glass_rain("glass"), title("t", "En el cristal")])

composition = Composition(scenes=scenes)


def sound(out):
    from vectorframes.sound import SoundDesign

    design, t = SoundDesign(composition.duration), 0.0
    for s, sky in zip(scenes, skies, strict=True):
        sky.sound(design, t, s.duration)
        t += s.duration
    design.export(out)


track = File(__file__).parent / "build" / "weather.m4a"                       # build/ stays out of git
if track.exists():
    composition.audio = Audio(str(track))
if __name__ == "__main__":
    track.parent.mkdir(exist_ok=True)
    sound(str(track))
