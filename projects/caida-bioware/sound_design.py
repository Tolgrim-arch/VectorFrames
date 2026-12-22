"""Sound of caida-bioware. Skill: vf-sound-design. Run: python -m vectorframes mix caida-bioware  (writes mix.m4a)."""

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


# Materials of this world: light switches, wood of chairs, the iron of the hook, the latch of one door. No whooshes on cuts, no ambience:
# the music and its silences are in the storyboard (## Music and Music:).
design = board.sound_design(narration=voice)
pan = design.pan_from_x


def switches(t, pitch=0.0, gain=0.4, x=540):
    """The motif: a light that is switched. Attack and a little body; pitch goes down when lights go out."""
    design.add(t, "switch", gain=gain, pitch=pitch, pan=pan(x), vary=False, seed=3)


# 1. The latch: whoever cries shuts the world out. Very close and dry, alone.
t = at("puerta", "encerraba") + 0.40
design.add(t, "click", gain=0.42, pitch=-6, pan=0.1)
design.add(t + 0.03, "thud", gain=0.3, pitch=-3, length=0.6, pan=0.1)

# 3. The pieces try three wrong drawings: three dull switches. Then everything goes out and the ship comes on at once.
m = at("desorden", "magia")
for k, dt in enumerate((0.0, 0.95, 1.85)):
    switches(m + dt + 0.05, pitch=-4 + k, gain=0.24)
switches(at("desorden", "al final"), pitch=-9, gain=0.34)
g = at("desorden", "arreglaba")
switches(g, pitch=0, gain=0.6)
design.add(g + 0.02, "confirm", gain=0.22, pitch=-5, reverb=0.35)            # the reward the roof believes in; it comes back, larger, in 13

# 4-5. The applause of the lazy one (two claps), and the blackout nobody expected.
f = at("otra-vez", "funcionado")
for dt in (0.08, 0.34):
    design.add(f + dt, "snap", gain=0.2, pitch=-7, reverb=0.25, pan=0.12)
switches(at("nieve", "no apareció"), pitch=-9, gain=0.62)

# 6. The bundle falls: the lightest chair last. Wood on wood, one heavy body under it.
ln = at("sillas", "línea")
design.add(at("sillas", "EA") + 0.6, "switch", gain=0.22, pitch=-10, reverb=0.2, pan=0.15)      # the hook stops: iron
design.add(ln + 0.15, "thud", gain=0.62, pitch=-2)
for k, dt in enumerate((0.17, 0.23, 0.30, 0.38)):
    design.add(ln + dt, "tap", gain=0.42 - 0.06 * k, pitch=-5 + 2 * k, pan=(-0.2, 0.1, -0.05, 0.2)[k])

# 7. It does not fit: two knocks, the second lower and more tired. Then the tug.
design.add(at("enchufe", "sabemos"), "tap", gain=0.55, pitch=-6, pan=0.2)
design.add(at("enchufe", "hacer"), "tap", gain=0.5, pitch=-9, pan=0.2)

# 8. The bundle leaves with a long scrape, and the lame chair is put down: two uneven feet.
design.add(at("marcas", "volvió") - 0.1, "slide", gain=0.32, pitch=-5, length=1.2)
solo = at("marcas", "un solo") - 0.1
design.add(solo + 0.82, "tap", gain=0.42, pitch=-3, pan=-0.25)
design.add(solo + 1.0, "tap", gain=0.28, pitch=1, pan=-0.2)

# 9. Four rows of light, climbing, and the fifth that does not come: the scale stops before it resolves.
a, b = at("la-mitad", "Tuvo"), at("la-mitad", "mitad")
design.ladder([a + 0.02 + k * max(0.08, (b - a) / 3) for k in range(4)], "switch", gain=0.3)

# 10. In the silence after the quote the microphone leaves; what hung behind creaks once.
design.add(at("microfono", "quitado") + 0.25, "switch", gain=0.3, pitch=-12, reverb=0.4)

# 11-12. Going out: each group lower than the last. Then the tape falls (paper) and one last lamp, alone.
d = at("mudanza", "despidos")
for k in range(6):
    switches(d + 0.075 * k, pitch=-2 - 1.2 * k, gain=0.26, x=(135, 855, 495, 945, 225, 675)[k])
c = at("octubre", "cerró")
for k in range(5):
    switches(c + 0.15 + 0.15 * k, pitch=-5 - 1.5 * k, gain=0.3)
design.add(at("octubre", "canceló") + 0.35, "slide", gain=0.22, pitch=3, length=0.7)
switches(at("octubre", "Mass") + 0.12, pitch=-9, gain=0.6)

# 13. The same switch of the ship, but now we see the hands: five lamps, and the one of the room.
g2 = at("lamparas", "gente")
for k in range(5):
    switches(g2 + (0.02, 0.05, 0.08, 0.1, 0.12)[k], pitch=k - 2, gain=0.34, x=(230, 850, 850, 230, 850)[k])
switches(at("lamparas", "como"), pitch=0, gain=0.62, x=230)
design.add(at("lamparas", "sala") + 0.4, "confirm", gain=0.36, pitch=-5, reverb=0.35)

# 14. The surname: the last light of the film.
switches(at("creditos", "apellido"), pitch=0, gain=0.55)

if __name__ == "__main__":
    print(design.export(HERE / "mix.m4a"))
