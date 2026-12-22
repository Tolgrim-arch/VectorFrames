"""VectorFrames: deterministic vector motion graphics compiled to HyperFrames."""

from vectorframes.actor import Actor
from vectorframes.animation import Anim, Key, Layered, along, keys, loop, pop_in, stagger, wiggle
from vectorframes.bighand import BigHand
from vectorframes.bigtools import BigEraser, BigLens, BigMagnet, BigPencil
from vectorframes.chronology import Chronology, Event
from vectorframes.composition import Audio, Composition, Scene, compile_hyperframes
from vectorframes.easing import EASINGS, cubic_bezier
from vectorframes.elements import Ellipse, Gradient, Group, Outline, Path, Rect, Text
from vectorframes.images import Picture, sprite
from vectorframes.storyboard import Storyboard
from vectorframes.world import Globe, WorldMap

__version__ = "0.1.0"
__all__ = [
           "EASINGS",
           "Actor",
           "Anim",
           "Audio",
           "BigEraser",
           "BigHand",
           "BigLens",
           "BigMagnet",
           "BigPencil",
           "Chronology",
           "Composition",
           "Ellipse",
           "Event",
           "Globe",
           "Gradient",
           "Group",
           "Key",
           "Layered",
           "Outline",
           "Path",
           "Picture",
           "Rect",
           "Scene",
           "Storyboard",
           "Text",
           "WorldMap",
           "along",
           "compile_hyperframes",
           "cubic_bezier",
           "keys",
           "loop",
           "pop_in",
           "sprite",
           "stagger",
           "wiggle",
]
