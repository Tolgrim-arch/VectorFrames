"""The PixelAI spot with original music: python -m vectorframes render examples/pixelai/spot_music.py"""

import runpy
from pathlib import Path

from vectorframes import Audio
from vectorframes.music import Score
from vectorframes.sound import SoundDesign

HERE = Path(__file__).parent
MIX = HERE / "build" / "mix_music.m4a"

base = runpy.run_path(str(HERE / "sound_design.py"))
T, sd, composition = base["T"], base["sd"], base["comp"]
# It holds its breath on the turn ("Eso"), enters with the name and is complete with what the tool does and with the invitation.
music = Score("drive", [(0, 1), (T("Eso"), 0), (T("PixelAI Tools"), 2), (T("Con"), 3), (T("Necesitas"), 2), (T("Código"), 1), (T("Búscalo"), 3)], seed=3)
design = SoundDesign(sd.duration, narration=sd.narration, words=sd.words, music=music)
for c in sd.cues:       # matched levels are stronger than the raw ones these gains were written for
    c.gain, c.duck = c.gain * 0.55, True
    design.cues.append(c)

MIX.parent.mkdir(exist_ok=True)
design.export(MIX)
composition.audio = Audio(str(MIX))
