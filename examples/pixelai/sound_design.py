"""Sound design for the PixelAI spot: `python examples/pixelai/sound_design.py` writes mix.m4a.

Every cue is tied to a word of the narration or to a scene cut of spot.py.
"""

from __future__ import annotations

import runpy
from pathlib import Path

from vectorframes.sound import Ambience, SoundDesign

HERE = Path(__file__).parent
spot = runpy.run_path(str(HERE / "spot.py"))
T, cuts, comp = spot["T"], spot["cuts"], spot["composition"]

sd = SoundDesign(comp.duration, narration=HERE / "narration.m4a", words=spot["words"],
                 ambience=Ambience(root_hz=55, level=0.05, brightness=0.3), duck_db=-6, polish=False)  # the approved mix: raw effect levels, before they were matched

# 1 · hook: broken pixel art
sd.add(0.0, "glitch", gain=0.8)
sd.add(T("borroso") - 0.05, "glitch", gain=0.6, pan=-0.3)
sd.add(T("artefactos"), "retro-damage", gain=0.45, pan=0.3)
sd.add(T("escala"), "error", gain=0.5)
# cuts: whoosh peaks land on each cut, alternating direction
for k, c in enumerate(cuts[1:-1]):
    sd.transition(c, direction=(-1) ** k, kind=("whoosh", "swish")[k % 2])
# 2 · logo reveal
sd.add(cuts[1], "cinematic-hit", gain=0.9, duck=False)
sd.build_up(T("PixelAI Tools"), gain=0.55, length=0.8)
sd.add(T("PixelAI Tools") - 0.05, "logo-reveal", gain=0.8, duck=False)
# 3 · terminal + pixel build + chips (rising ladder)
sd.add(cuts[2] + 0.3, "tick", gain=0.4, pan=-0.4)
sd.add(cuts[2] + 1.9, "tick", gain=0.4, pan=-0.4)
sd.ladder([T("Python"), T("comandos"), T("agentes")], "pop", gain=0.7, pans=[-0.3, 0.3, 0.0])
sd.add(T("producción"), "sparkle", gain=0.6)
# 4 · montage: one impact per asset, each a step higher; gems get magic
items = [T("edificios"), T("criaturas"), T("naturaleza"), T("gemas"), T("sprite stacks")]
sd.ladder(items, "punch", gain=0.55)
sd.add(T("gemas") + 0.05, "magic-burst", gain=0.5, pan=0.2)
sd.add(T("criaturas") + 0.1, "bounce", gain=0.5, pan=-0.2)
# 5 · rig + QA: rising checks, export pickups
sd.add(T("rigging"), "power-up", gain=0.5)
sd.ladder([T("contratos"), T("puntajes"), T("hojas de revisión")], "confirm", start=2, gain=0.75)
sd.add(T("PNG"), "pickup", gain=0.6, pan=-0.3)
sd.add(T("GIF"), "pickup", gain=0.6, pan=0.3)
# 6 · ending: value chips, end card hit, GitHub reward, final stinger
sd.ladder([T("Código"), T("Resultados"), T("Control")], "blip", start=4, gain=0.55)
sd.add(T("Búscalo") - 0.02, "cinematic-hit", gain=0.85, duck=False)
sd.add(T("GitHub"), "achievement", gain=0.6)
sd.add(T("nivel") + 0.15, "stinger", gain=0.8, duck=False)

if __name__ == "__main__":
    print(sd.export(HERE / "mix.m4a"), len(sd.cues), "cues")
