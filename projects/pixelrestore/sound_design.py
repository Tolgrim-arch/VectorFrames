"""Sound of pixelrestore. Skill: vf-sound-design. Run: python -m vectorframes mix pixelrestore  (writes mix.m4a)."""

import runpy
from pathlib import Path

from vectorframes.project import find_voice

HERE = Path(__file__).parent
video = runpy.run_path(str(HERE / "video.py"))
board = video["board"]
voice = find_voice(HERE)

T = {b.id: b.start for b in board.beats}


def at(scene, phrase):
    """Global time at which `phrase` is said in that scene."""
    from vectorframes.captions import find_phrase

    return find_phrase(board.words, phrase, after=T[scene] - 0.01)[0]


# Materials of this world: the counter on the wall (ticks), the body of the slime (rubber), pixels (one chip note). No whooshes on cuts, no ambience.
# Motif: the counter. It races and jams (1), comes down (7) and starts again (9). The music and its silences are in the storyboard.
design = board.sound_design(narration=voice)
pan = design.pan_from_x


def counter(t0, t1, up=True, n=9, gain=0.2):
    """Ticks that get closer together while the number runs."""
    for i in range(n):
        k = i / (n - 1)
        design.add(t0 + (t1 - t0) * (k ** 0.6 if up else k), "tick", gain=gain, pitch=(5 if up else -5) * k, pan=0.12, vary=False, seed=3)


# 1. The counter races and jams on 12.218; the slime jumps and lands.
end = at("paciente", "diez mil") + 0.35
counter(at("paciente", "más"), end)
design.add(end, "thud", gain=0.5, pan=0.12)
design.add(end + 0.01, "click", gain=0.3, pitch=-6, pan=0.12)
design.add(end + 0.36, "landing", gain=0.3, pitch=-2)

# 2. The drop touches the body; then the rash, dry, with the music stopped: digital dirt, once in the video.
design.add(at("sarpullido", "turquesa") + 0.32, "bounce", gain=0.22, pitch=4, length=0.5, pan=pan(712))
design.add(at("sarpullido", "sarpullido") + 0.12, "glitch", gain=0.45, pan=pan(712))

# 3. The strips open one against the other: card on card, no melody.
t = at("muestrario", "turquesa")
for i in range(4):
    design.add(t - 0.1 + 0.2 * i, "tap", gain=0.15, pitch=2 + i, pan=-0.3 + 0.15 * i)

# 4. The yellow frame closes on one square.
design.add(at("cuadrito", "cuadrito") + 0.35, "click", gain=0.28, pitch=2, pan=0.15)

# 5. The frame turns on its nail: wood that rubs, and nothing behind.
design.add(at("retrato", "pixel art") + 0.5, "slide", gain=0.3, pitch=-6, length=0.6)

# 6. The pulse: one soft beat, always at the same distance, because that is what the program hears. Then the ruler, and the grid is closed.
a, b = at("pulso", "bordes"), at("pulso", "distancia") + 0.3
for i in range(5):
    design.add(a + (b - a) * (i + 0.5) / 5, "blink", gain=0.2, pitch=-7, vary=False, seed=5, pan=-0.4 + 0.2 * i)
m0, m1 = at("pulso", "mide"), at("pulso", "escondida") - 0.4
for i in range(0, 30, 3):
    design.add(m0 + (m1 - m0) * i / 30, "tick", gain=0.16, vary=False, seed=3, pan=-0.4 + 0.027 * i)
design.add(at("pulso", "escondida") + 0.45, "switch", gain=0.3)

# 7. The counter comes down in the silence of the music. Ten chips climb a scale: the reward. Seven change at once; the strawberry lands.
a, b = at("fresa", "un solo color") - 0.1, at("fresa", "cuadro") + 0.25
counter(a, b, up=False)
design.add(b, "click", gain=0.35, pitch=-3, pan=0.12)
ten = at("fresa", "Diez")
design.ladder([ten + 0.04 * i for i in range(10)], "blip", gain=0.13, pans=[-0.4 + 0.08 * i for i in range(10)])
design.add(at("fresa", "siete") + 0.12, "pickup", gain=0.3)
berry = at("fresa", "fresa")
design.add(berry + 0.24, "jump", gain=0.25, pitch=-3)
design.add(berry + 0.58, "landing", gain=0.35, pitch=-2)

# 8. The wrong grid, and the click that corrects it.
design.add(at("ordenador", "no acierta") - 0.1, "cancel", gain=0.28, pan=0.1)
design.add(at("ordenador", "corriges") + 0.1, "click", gain=0.4, pan=pan(818))
design.add(at("ordenador", "corriges") + 0.16, "confirm", gain=0.22, pan=pan(818))

# 9. The strawberry leaves hopping, the glass of the potion lands on the bed, and the counter runs again until it jams higher.
go, count = at("siguiente", "suéltale"), at("siguiente", "cuántos")
for i in range(3):
    design.add(go - 0.3 + 0.34 * i, "jump", gain=0.14, pitch=3, pan=-0.4 - 0.15 * i)
design.add(go + 0.72, "landing", gain=0.3, pitch=2)
design.add(go + 0.73, "blink", gain=0.22, pitch=-3)
counter(count, count + 0.95, n=11)
design.add(count + 0.95, "thud", gain=0.5, pan=0.12)
design.add(count + 0.96, "click", gain=0.3, pitch=-6, pan=0.12)

if __name__ == "__main__":
    print(design.export(HERE / "mix.m4a"))
