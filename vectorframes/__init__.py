"""VectorFrames: deterministic vector motion graphics compiled to HyperFrames."""

from vectorframes.actor import Actor
from vectorframes.animation import Anim, Key, Layered, along, formula, keys, loop, pop_in, stagger, wave, wiggle
from vectorframes.bighand import BigHand
from vectorframes.bigtools import BigEraser, BigLens, BigMagnet, BigPencil
from vectorframes.camera3d import Camera3D
from vectorframes.chronology import Chronology, Event
from vectorframes.composition import Audio, Composition, Scene, compile_hyperframes
from vectorframes.deform import Deform, Puppet, Rig
from vectorframes.easing import EASINGS, cubic_bezier
from vectorframes.elements import Circle, Ellipse, Gradient, Group, Outline, Path, Rect, Text
from vectorframes.images import Picture, sprite
from vectorframes.moves import animate
from vectorframes.shaders import Shader
from vectorframes.shapeguys import ShapeGuy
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
           "Camera3D",
           "Chronology",
           "Circle",
           "Composition",
           "Deform",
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
           "Puppet",
           "Rect",
           "Rig",
           "Scene",
           "Shader",
           "ShapeGuy",
           "Storyboard",
           "Text",
           "WorldMap",
           "along",
           "animate",
           "compile_hyperframes",
           "cubic_bezier",
           "formula",
           "keys",
           "loop",
           "pop_in",
           "sprite",
           "stagger",
           "wave",
           "wiggle",
]
