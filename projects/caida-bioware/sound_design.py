"""Sound of caida-bioware. Skill: vf-sound-design. Run: python -m vectorframes mix caida-bioware  (writes mix.m4a)."""

import runpy
from pathlib import Path

from vectorframes.project import find_voice

HERE = Path(__file__).parent
video = runpy.run_path(str(HERE / "video.py"))
board = video["board"]
voice = find_voice(HERE)

# Holds the storyboard's Sound cues and nothing else. Every addition needs a reason that can be written next to it.
# The music comes from the storyboard too (## Music, and Music: in the scenes). Skill: vf-music.
design = board.sound_design(narration=voice)

if __name__ == "__main__":
    print(design.export(HERE / "mix.m4a"))
