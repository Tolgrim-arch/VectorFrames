"""The digital failures over ready places: a glitch that breaks the world a little more each time, a blue screen in the sky, a blackout with sparks, a world that comes apart in pixels, and one that turns into another.
    python -m vectorframes preview examples/faults.py --real --count 12    # as the browser paints it
    python examples/faults.py                                              # its sound; then
    python -m vectorframes render examples/faults.py -o out.mp4"""

from pathlib import Path as File

from vectorframes import Audio, Composition, Group, Rect, Scene, Text, keys
from vectorframes.faults import fault
from vectorframes.irasuto import Irasuto
from vectorframes.places import Camera
from vectorframes.scenery import scenery

INK, PAPER = "#22304a", "#fff6e2"
scenes, failures = [], []


def ana(mood, pose):
    return Irasuto("ana", hair="ponytail", top="hoodie", top_color="#f2b84f", finish="soft_chalk").feel(mood).pose(pose)


def title(text, y=330):
    wide = 56 * len(text) + 100
    return Group("t", x=540, y=y, children=[Rect("t_p", w=wide, h=150, r=30, fill=PAPER), Text("t_t", text=text, x=0, y=0, size=92, fill=INK, weight=900)])


def show(slug, f, dur, elements):
    scenes.append(Scene(slug, dur, background="#000000", elements=elements))
    failures.append(f)


walk = lambda dur: Camera(x=keys((0, -0.15), (dur, 0.15, "smooth")))

D = 4.4
f = fault("glitch", at=(0.9, 2.5))
street = scenery("tokyo-street", "night").stand(ana("scared", "clasp"), "street", tall=1.5)
show("glitch", f, D, f.over(street, D, walk(D), things=[title("Glitch")]))              # the title is in `things`: it breaks too

D = 4.8
f = fault("bluescreen", at=1.3, full=1.7, text="El juego tuvo un problema y necesita reiniciarse.", code="ERROR: PARCHE_DEL_DIA_UNO")
crossing = scenery("shibuya", "noon")
crossing.stand(ana("panicked", "cheeks"), next(iter(crossing.spots)), tall=1.5)
show("azul", f, D, f.over(crossing, D, walk(D)))

D = 5.0
f = fault("blackout", at=1.0, back=3.7)
lane = scenery("tokyo-street", "night").stand(ana("worried", "clasp"), "street", tall=1.5)
show("apagon", f, D, f.over(lane, D, walk(D)))

D = 4.6
f = fault("pixels", at=0.7)                                                      # she stays, alone, in the empty level
stall = scenery("noodle-stall", "afternoon")
stall.stand(ana("worried", "wave"), 0.15, 4.2, tall=1.5)
show("pixeles", f, D, f.over(stall, D))

D = 4.0
f = fault("pixels", at=0.4, dur=1.8, wind=(-1, -0.3), keep=False, into=[scenery("server-room", "night").element("next", D, Camera(z=keys((0, 0), (D, 0.5, "smooth"))))])
wood = scenery("forest-river", "morning")
show("cambio", f, D, f.over(wood, D))

composition = Composition(scenes=scenes)


def sound(out):
    from vectorframes.sound import SoundDesign

    design, t = SoundDesign(composition.duration), 0.0
    for s, failure in zip(scenes, failures, strict=True):
        failure.sound(design, t, s.duration)
        t += s.duration
    design.export(out)


track = File(__file__).parent / "build" / "faults.m4a"                        # build/ stays out of git
if track.exists():
    composition.audio = Audio(str(track))
if __name__ == "__main__":
    track.parent.mkdir(exist_ok=True)
    sound(str(track))
