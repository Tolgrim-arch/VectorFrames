---
name: vf-motion-fx
description: Ready movement library for After Effects-style motion, 45 movements, 3D camera, 20 shaders, deformation, hand strokes, visual tricks. Use when one is named or an animation looks stiff.
---

# The library of movement

It exists and it is tested. You say what happens and in which second; do not write keyframes for a bounce, a filter for a glow or a projection for 3D.

| The user says | What it is | How it enters the scene |
|---|---|---|
| **Movimientos Vivos**: headbop, wiggle, latido, golpe, salto, gelatina... | `vectorframes.moves` | `animate(e, slam(at=1), headbop(bpm=112))` instead of `e` |
| **Cámara 3D**, parallax, 3D cards, 3D letters | `Camera3D` | `cam.layer(...)`, `cam.to(...)`, and `cam.element(dur)` |
| **Shaders**: bloom, neón, glitch, agua, VHS, desenfoque... | `vectorframes.shaders` | `Shader("id", [children], bloom(), chroma(5))` |
| **Deformación Elástica**: estirar y aplastar, bandera, títere, huesos | `vectorframes.deform` | `Deform("id", [children], squash(0.3), wave(12))`, `Puppet`, `Rig` |
| **Trazos a Mano**: círculo, subrayado, flecha, tachón, marcador | `vectorframes.strokes` | `mark(e, "circle", at=1)`, after `e` |
| **Trucos Visuales**: cremallera, vaso que se llena, telón, romper, despegar, transiciones | `vectorframes.tricks` | elements of the scene, or `composition.overlay(...)` over a cut |

**Every name, one line each:** `python -m vectorframes moves`. **Arguments of one, or of a group:** `python -m vectorframes moves zipper`, `moves shaders`. **They also answer to the Spanish names of README.md:** `moves cremallera`, `moves cabeceo`. **All of them moving:** `python -m vectorframes preview examples/motion.py --count 40`. A film made with them: `examples/motion_reel.py`.

**A whole video that must be dynamic, elastic or cut on a song**, and not one effect: begin in `vf-kinetic`.

## From the request to the animation
1. **What happens?** Choose by meaning: something is announced → `slam`, `stretch_in`; joy → `hop`, `tada`; a mistake → `nope`, `glitch`; danger → `rattle`, `shake`; it fills up → `Liquid`; the truth was under it → `peel`, `zipper`; it is over → `shatter`, `iris`.
2. **Entrance, life, accent, exit.** Every important thing enters with weight, has a small life while it waits, answers to its word and leaves. Chain them: `animate(e, pop(at=0.4), breathe(), punch(at=s.T("gratis")), leave(at=3))`.
3. **Read the reference** of what you use, copy the nearest recipe, and change words, colours and seconds.
4. **Look at it in motion**, in consecutive frames: `python -m vectorframes preview file.py --from 1.0 --to 1.6 --count 12`.

## A complete file
"Que GRATIS caiga con fuerza y brille, y que una cremallera abra la escena":
```python
from vectorframes import Composition, Scene, Shader, Text, animate
from vectorframes.moves import breathe, slam
from vectorframes.shaders import bloom, chroma
from vectorframes.strokes import mark
from vectorframes.tricks import zipper
from vectorframes.animation import keys

D = 4
word = Text("free", text="GRATIS", size=230, fill="#ffd76a", weight=900)
lit = Shader("lit", [word], chroma(keys((0, 0), (1.5, 0), (1.52, 18), (1.9, 0, "out"))), bloom(0.8))
hit = animate(lit, slam(at=1.5), breathe())                        # drawn around (0, 0)...
hit.x, hit.y = 540, 900                                            # ...and put in its place afterwards
line = mark((180, 780, 900, 1020), "double", at=2.1, color="#ff5a3c")
composition = Composition(scenes=[Scene("s", D, background="#22304a", elements=[hit, line, zipper("zip", at=0.1, dur=1.1)])])
```

## How lively
- **Everything that matters is alive; one thing leads.** The rest accompanies with a quarter of its strength (`wiggle(amount=0.3)`, `breathe`), out of phase. If two things shout, neither is heard.
- **A blow needs a consequence**: `slam` + `cam.shake` or `dust` + a peak of `chroma` + the sound, all in the same frame. That sum is what looks expensive.
- **Rhythm**: `bpm=` or `beats=[seconds]` in the loops, `cam.beat(beats)`. Cuts, blows and loops on the same beat.
- **Contrast**: after a second of storm, a second in which only one thing breathes. Without it nothing is dynamic.
- **Text is read still**: at least 0.6 s without a strong movement for each three words.
- **One world**: choose three or four families and repeat them in the whole video.

## The six mistakes
- **Twice in the scene.** What you give to `animate`, `Shader`, `Deform`, `peel`, `shatter` or a camera is drawn by it: do not add it again. Only what a `mark` surrounds is added, before the mark.
- **A thing that is not around (0, 0)** given to `cam.layer(x=, y=)`: draw it around (0, 0), or give no x and y.
- **Deforming the whole scene.** What bends or turns in 3D is stored for each frame. Deform the thing that matters; under 12 MB of HTML the render does not notice.
- **`Blend` inside a `Shader` or a group with opacity** mixes only with what is inside: put it directly in the scene.
- **A person of vector-irasutoya inside `animate`.** Use `ana.move(hop(at=1))` and `ana.present(card, at=2, enter="slam")`, so that hair, eyes and arm answer (`vf-characters`, part 4).
- **An effect with no reason.** Glitch on a word that is not broken, 3D on a list: remove it.

References: `references/living.md` movements · `references/camera.md` 3D · `references/shaders.md` light and lens · `references/elastic.md` deformation, puppets and bones · `references/strokes-tricks.md` lines by hand, tricks and transitions.
