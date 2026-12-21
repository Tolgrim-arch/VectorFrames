"""VectorFrames: deterministic vector motion graphics compiled to HyperFrames."""

from vectorframes.actor import Actor
from vectorframes.animation import Anim, Key, Layered, keys, loop, pop_in, stagger, wiggle
from vectorframes.composition import Audio, Composition, Scene, compile_hyperframes
from vectorframes.easing import EASINGS, cubic_bezier
from vectorframes.elements import Ellipse, Group, Path, Rect, Text
from vectorframes.storyboard import Storyboard

__version__ = "0.1.0"
__all__ = [
           "EASINGS",
           "Actor",
           "Anim",
           "Audio",
           "Composition",
           "Ellipse",
           "Group",
           "Key",
           "Layered",
           "Path",
           "Rect",
           "Scene",
           "Storyboard",
           "Text",
           "compile_hyperframes",
           "cubic_bezier",
           "keys",
           "loop",
           "pop_in",
           "stagger",
           "wiggle",
]
