"""The ready places (Escenarios 3D), with people in them and a camera that walks: a scene for each place and moment.
    python -m vectorframes place noodle-stall                                 # the five moments of one, in a sheet
    python -m vectorframes render examples/places.py                          # a few minutes: 3D without a graphics card"""

from vectorframes import Composition, Scene
from vectorframes.animation import keys
from vectorframes.irasuto import Irasuto
from vectorframes.places import Camera
from vectorframes.scenery import scenery

D = 1.5


def guest(id):
    return Irasuto(id, hair="ponytail", top="tee", top_color="#f2b84f", bottom="shorts", bottom_color="#5a77a8", hair_color="#5b3a34", extras=("backpack",), finish="soft_chalk").feel("happy").pose("wave")


def cook(id):
    return Irasuto(id, hair="short", top="tee", top_color="#f6efe2", bottom="trousers", bottom_color="#474665", hair_color="#3b3540", finish="soft_chalk").feel("joyful")


def scene(name, light, spot, slide=(-0.35, 0.25), turn=(-2.5, 2)):
    id = f"{name}-{light}"
    place = scenery(name, light)
    if "cook" in place.spots:
        place.stand(cook(f"cook-{light}"), "cook", tall=1.68)                  # the counter covers him to the waist
    place.stand(guest(f"guest-{id}"), spot, tall=1.5)
    camera = Camera(x=keys((0, slide[0]), (D, slide[1], "smooth")), turn=keys((0, turn[0]), (D, turn[1], "smooth")))
    return Scene(id, D, background="#000000", elements=[place.element(f"at-{id}", D, camera)])


composition = Composition(scenes=[scene("console-shop", "afternoon", "pavement"), scene("noodle-stall", "morning", "guest"), scene("noodle-stall", "night", "guest")])
