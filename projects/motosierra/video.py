"""motosierra. The plan is beats.md. Look at it: python -m vectorframes boards motosierra. Make it: python -m vectorframes render motosierra"""

import math  # noqa: F401
from pathlib import Path

from vectorframes.project import project_look
from vectorframes.pulse import Camera, Clock, Pulse, Song, Spin, box, cylinder, gear, hud, join, track  # noqa: F401

look = project_look(Path(__file__).parent)      # materials, skies and signs of the style: change them for this video
ck = Clock(120, 16)                             # bpm, bars: 32 s
song = Song(ck, "engine", [(0, "kick hat bass")])
v = Pulse(ck, song, theme=look.THEME, line=look.LINE)

# Declare what happens: v.on("name", [beats], "clack"), v.sign(0, 7.75, ["TITLE"]), v.tag(...). Then draw it with the same names: v.glow("name", t).


@v.draw
def picture(c, t):
    c.sky(look.SKY)


pulse = v
