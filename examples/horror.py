"""Fog for a story of terror: a wood at night where the lamp goes off and somebody is there, and a hospital whose corridor fills with fog.
    python -m vectorframes preview examples/horror.py --real --at 0.6 2.6 4 5.4 8
    python examples/horror.py                                              # its sound; then
    python -m vectorframes render examples/horror.py -o out.mp4"""

from pathlib import Path as File

from vectorframes import Audio, Composition, Ellipse, Group, Path, Scene, keys
from vectorframes.faults import fault
from vectorframes.irasuto import Irasuto
from vectorframes.places import Camera
from vectorframes.scenery import scenery
from vectorframes.shaders import Shader, grade, vignette
from vectorframes.weather import weather
from vectorframes.weather_snow import mist


def ana(mood, pose):
    return Irasuto("ana", hair="ponytail", top="hoodie", top_color="#f2b84f", finish="soft_chalk").feel(mood).pose(pose)


def stranger(at, eyes_at):
    """Somebody of whom only the outline is seen, 660 px high with its feet at 0: comes out of the fog at `at`, and its eyes light up at `eyes_at`."""
    body = Path("who_b", d="M -58 0 L -66 -210 C -92 -230 -112 -300 -110 -380 C -108 -450 -70 -482 -26 -494 L -24 -524 C -56 -548 -60 -660 0 -660 C 60 -660 56 -548 24 -524 L 26 -494 C 70 -482 108 -450 110 -380 C 112 -300 92 -230 66 -210 L 58 0 Z", fill="#0b0f22")
    eyes = [Ellipse(f"who_e{s}", x=s * 21, y=-588, rx=9, ry=7, fill="#fff1c9") for s in (-1, 1)]
    return Group("who", children=[body, Group("who_e", children=eyes, opacity=keys((0, 0), (eyes_at, 0), (eyes_at + 0.5, 1)))], opacity=keys((0, 0), (at, 0), (at + 0.9, 1)))


def scary(elements, corners=0.85):
    """The night without its blue sweetness: darker, with less colour and black corners."""
    return [Shader("dread", elements, grade(brightness=-0.13, contrast=1.12, saturation=0.5, tint="#0d1f24", mix=0.14)), vignette("corners", strength=corners)]


# 1. The lamp fails, and when the eye gets used to the dark somebody is there, between two banks of fog.
D1 = 5.0
fog = weather("fog", "night", strength=1.0)
wood = scenery("forest", fog.light).stand(stranger(2.2, 3.5), 0.75, 7.4, tall=2.0).stand(ana("scared", "clasp"), -0.35, 4.3, tall=1.5)
dark = fault("blackout", at=1.6, sparks=())
wood_scene = Scene("wood", D1, background="#000000", elements=scary(dark.over(wood, D1, Camera(z=keys((0, 0), (D1, 0.5, "smooth"))), weather=fog)))

# 2. In a room the weather stays outside: the fog of a corridor is `mist`, low, in front of the place. In `things`, so that it goes dark with the room.
D2 = 4.0
ward = scenery("hospital-reception", "night").stand(ana("scared", "clasp"), 0.1, 3.6, tall=1.5)
low = [mist("low", y=1500, h=900, color="#a9b8bd", strength=0.85, wind=34), mist("floor", y=1800, h=620, color="#c3cfd2", strength=0.9, wind=-52, seed=4)]
out = fault("blackout", at=1.2)
ward_scene = Scene("ward", D2, background="#000000", elements=scary(out.over(ward, D2, Camera(z=keys((0, 0), (D2, 0.45, "smooth"))), things=low), corners=0.55))

OUT = File(__file__).parents[1] / "build" / "horror.m4a"
composition = Composition(scenes=[wood_scene, ward_scene], audio=Audio(str(OUT)) if OUT.is_file() else None)

if __name__ == "__main__":
    from vectorframes.sound import SoundDesign
    from vectorframes.weather_sound import wind_bed

    design = SoundDesign(composition.duration)
    fog.sound(design, 0.0, D1)
    dark.sound(design, 0.0, D1)
    design.track(D1, lambda: wind_bed(D2, roar=0.5))
    out.sound(design, D1, D2)
    OUT.parent.mkdir(exist_ok=True)
    print(design.export(OUT))
