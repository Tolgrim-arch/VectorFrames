"""More weathers over ready places and over a flat scene: snow, a blizzard, fog, cherry petals, autumn, an aurora, a rainbow and a flood. Five of them take a word, each one its own way.
    python examples/nature.py                                           # its sound; then
    python -m vectorframes render examples/nature.py out.mp4"""

from pathlib import Path as File

from vectorframes import Audio, Composition, Group, Path, Rect, Scene, Text, keys
from vectorframes.irasuto import Irasuto
from vectorframes.places import Camera
from vectorframes.scenery import scenery
from vectorframes.weather import weather
from vectorframes.weather_flood import crate, duck, paper_boat
from vectorframes.weather_leaves import whirl
from vectorframes.weather_snow import frost, snow_cap

INK, PAPER = "#22304a", "#fff6e2"
scenes, skies = [], []


def ana(mood, pose, **kw):
    return Irasuto("ana", hair="ponytail", top="hoodie", top_color="#f2b84f", finish="soft_chalk", **kw).feel(mood).pose(pose)


def title(id, text, y=300, x=540):
    wide = 62 * len(text) + 90
    return Group(id, x=x, y=y, children=[Rect(f"{id}_p", w=wide, h=150, r=30, fill=PAPER), Text(f"{id}_t", text=text, x=0, y=0, size=92, fill=INK, weight=900)])


def show(slug, w, dur, elements):
    scenes.append(Scene(slug, dur, background="#000000", elements=elements))
    skies.append(w)


D = 4.0
w = weather("flood", "noon", level=keys((0, 0.12), (3.2, 0.5, "smooth"))).take(title("t", "Se filtró", 300), at=0.8, x=640, size=0.8)      # an idea: a leak of data
servers = scenery("server-room", w.light).stand(ana("panicked", "cheeks"), "rack", tall=1.4).afloat(duck("d"), 0.3, 2.45, 0.27).afloat(paper_boat("b"), 0.5, 4.6, 0.3, seed=2)
show("filtracion", w, D, w.over(servers, D))

w = weather("snow", "night")
stall = scenery("noodle-stall", w.light).stand(ana("happy", "wave"), "guest", tall=1.5)
show("nieve", w, D, [*w.over(stall, D, Camera(zoom=keys((0, 1), (D, 1.06, "smooth")))), title("t", "Nieve"), snow_cap("cap", 380, x=540, y=226, at=0.2, dur=3)])

w = weather("blizzard", "afternoon").take(title("t", "Ventisca"), at=1.8)
wood = scenery("forest", w.light).stand(ana("scared", "clasp"), "path", tall=1.5)
show("ventisca", w, D, [*w.over(wood, D), frost("ice", at=0.4, dur=3)])

w = weather("fog", "morning").take(title("t", "Niebla"), at=1.5)
lane = scenery("old-street", w.light).stand(ana("worried", "chin"), "street", tall=1.5)
show("niebla", w, D, w.over(lane, D, Camera(z=keys((0, 0), (D, 0.5, "smooth")))))

w = weather("petals", "morning", gusts=(2.0,))
quiet = scenery("quiet-street", w.light).stand(ana("happy", "wave"), "street", tall=1.5)
show("petalos", w, D, [*w.over(quiet, D), title("t", "Pétalos")])

w = weather("autumn", "afternoon").take(title("t", "Otoño"), at=1.8)
park = scenery("park", w.light).stand(ana("surprised", "point_up"), "path", tall=1.5)
show("otono", w, D, w.over(park, D))

w = weather("aurora", "night")
wood = scenery("forest", w.light).stand(ana("happy", "clasp"), "path", tall=1.5)
show("aurora", w, D, [*w.over(wood, D, Camera(turn=keys((0, -3), (D, 3, "smooth")))), title("t", "Aurora")])

w = weather("rainbow", "afternoon", at=0.5)
shrine = scenery("temple", w.light).stand(ana("happy", "cheer"), "path", tall=1.5)
show("arcoiris", w, D, [*w.over(shrine, D), title("t", "Arcoíris")])

w = weather("flood", "afternoon").take(title("t", "Inundación"), at=1.2, x=600)
street = scenery("tokyo-street", w.light).stand(ana("scared", "clasp"), "street", tall=1.5).afloat(crate("c"), -0.9, 5.0, 0.5, seed=3).afloat(duck("d"), 0.36, 2.15, 0.24)
show("inundacion", w, D, w.over(street, D))

w = weather("autumn", "afternoon", gusts=(1.6,))                               # the same over a flat drawing
hill, ground = Path("hill", d="M0 1470C260 1290 620 1300 1080 1430V1920H0Z", fill="#d9b072"), Rect("ground", x=540, y=1720, w=1080, h=560, fill="#c79a5b")
home = Group("home", x=250, y=1450, children=[Rect("hw", y=-120, w=330, h=250, fill="#ead6b8"), Path("hr", d="M-210 -230L0 -400L210 -230Z", fill="#a4554a"), Rect("hd", x=-70, y=-75, w=84, h=160, fill="#6d4a3f"), Rect("hn", x=78, y=-130, w=94, h=94, fill="#ffdf8f")])
show("plano", w, D, [*w.around(D, hill, ground, home, whirl("back", x=740, y=1610, at=0.9, front=False), ana("surprised", "cheeks", x=740, y=1650, size=1).element(D), whirl("fore", x=740, y=1610, at=0.9, front=True), floor=1480), title("t", "En plano")])

composition = Composition(scenes=scenes)


def sound(out):
    from vectorframes.sound import SoundDesign

    design, t = SoundDesign(composition.duration), 0.0
    for s, sky in zip(scenes, skies, strict=True):
        sky.sound(design, t, s.duration)
        t += s.duration
    design.export(out)


track = File(__file__).parent / "build" / "nature.m4a"                        # build/ stays out of git
if track.exists():
    composition.audio = Audio(str(track))
if __name__ == "__main__":
    track.parent.mkdir(exist_ok=True)
    sound(str(track))
