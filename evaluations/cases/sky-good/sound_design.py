"""Sound of sky-good. Voice and silence, plus two sounds of the light's material."""

import runpy
from pathlib import Path

from vectorframes.project import find_voice

HERE = Path(__file__).parent
video = runpy.run_path(str(HERE / "video.py"))
board = video["board"]
voice = find_voice(HERE)

design = board.sound_design(narration=voice)
design.add(board.beats[2].start + 0.15, "tick", gain=0.3, pitch=5)       # the red line crosses: one clean contact
design.add(board.beats[4].start, "sweep-down", gain=0.12, length=2.0)    # the sun goes down, almost unnoticed

if __name__ == "__main__":
    print(design.export(HERE / "mix.m4a"))
