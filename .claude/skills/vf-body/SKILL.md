---
name: vf-body
description: Contains the inside of a living body in dithered pixels (Cuerpo por Dentro), ready to use - skin cut from the side, a blood vessel with its cells, red and white cells, platelets, venom, antibodies, bacteria, clots, wounds that open and heal, a test tube - and the snakes of the style vector-irasutoya (Serpientes) that bite on the exact beat, with the dive of the camera from a character into the body and back. Use whenever a video is medical or biological - a haemorrhage, a wound, a bite, an infection, a medicine, how something heals - whenever a snake is seen, or when the user asks for a short like "science in 8 bits". It says what each piece means, what may be claimed with it, and the shape of a medical short that loops.
---

# The body, seen from inside

It exists: you say which piece, where, and on which beat it breaks or heals. Never draw cells, vessels or a snake by hand.
A whole film made with it: `projects/mordedura-serpiente/video.py` (a hiker is bitten, the camera goes into the leg, the venom works, the medicine arrives, the body repairs itself, and it starts again).

## Ready to copy
In a video on the beat (`--format pulse`, styles `vector-irasutoya,pixelbeat`), inside `@v.scene(a, b)`, return `[s.pixels("in", inside)]`:
```python
from vectorframes.pulse import Body, Vessel, dive
from vectorframes.pulse.body import arrive, healed, squash

wall = Vessel(cut={(1, 0, 0): healed(17, 48), (1, 0, 1): healed(18, 49)}, gap={(1, 0): healed(20, 47)})   # breaks on one beat, is repaired by another

def inside(c, t):                                              # t: seconds of the whole video
    b = ck.to_beat(t)
    body = Body(c, t, at=(33, 90), zoom=1.2, centre=(180, 392))    # the point of the body in the middle, how near, and where that falls on the canvas (under a sign)
    body.tissue(hurt=0.4)                                      # 0 healthy violet .. 1 bruised
    body.vessel(wall, b, flow=t, mood="wow")
    body.toxin(*wall.thread(1, 0, 0), bite=v.glow("snip", t))  # x, y is the point that its blades cut
    body.spill(wall, 1, 0, k=0, since=t - ck.at(20.5))         # red cell number 0 leaves through the opening
```
In a video with a voice, or in any `Scene`: `window("in", inside, w=1080)` of `vectorframes.pulse.film` is the same picture as an element, and `t` is then the second of the scene. Give the vessel seconds instead of beats.

**From a character into its body, and back**:
```python
return [dive("dv", [place, man.element(s.duration)], [s.pixels("in", inside)], s.at(8), x=454, y=1528)]     # arrives on beat 8; back=True comes out
```
`place` that does not move: `still("bg", scenery("forest", "morning").element("fo", 4), zoom=1.6)`, or each frame paints it again. `x, y` is the wound in px. Before it, push the camera slowly towards the same point, so that the viewer has already found it.

**The snake**, sharp and flat like the characters:
```python
viper = look.snake("viper", 868, 1625, 1.35, facing=-1).feel("angry", at=s.at(1)).strike(s.at(2), to=(454, 1528))   # its fangs are on `to` exactly at that second
```
`coat`: lancehead, green, rattle, grey. `way="slither"` travels at `speed` px per second. Outside that style: `from vectorframes.irasuto_snake import Snake`.

## The pieces
| Piece | What it is in reality | Its colour, always |
|---|---|---|
| `skin(holes=, wound=, clot=, crust=, hurt=)` | epidermis in rows, dermis with collagen fibres, fat. A wound heals from below: bring `wound` to 0 under its `crust` | peach, pink, yellow |
| `vessel(Vessel(...))` | a capillary: one flat cell of thickness, held by a net of collagen IV | pink, violet nuclei |
| its threads `cut=`, its openings `gap=` | the basement membrane; the hole through which blood leaves | gold |
| `red(...)`, `spill(...)` | red cells, inside and outside the vessel | red |
| `platelet(awake=)`, `fibrin(left, right, upto)` | the plug, and the threads that make it firm | orange, cream |
| `white(eat=)` | a macrophage that cleans | white |
| `drop`, `toxin(bite=, asleep=)` | venom, and an enzyme that cuts; asleep: neutralised | green, grey when asleep |
| `antibody(grip=, to=)` | antivenom, or your own defences | blue |
| `germ` | a bacterium | purple |
| `tube(tilt=, clotted=)` | blood in a glass: liquid stays level, a clot turns with the glass | |
| `blob`, `rope`, `face(mood=)` | for the organ that is missing | |

`arrive(since, start, end)` is a path that lands on its hit, `squash(since)` the jump of what was hit. A piece that is missing goes to `vectorframes/pulse/body.py`, not to the video.

## The shape of a medical short that loops
Measured in the two references that the user sent: 32 s exactly, 120 bpm, 64 beats; 80 % of the cuts on a beat.
| Beats | What |
|---|---|
| 0..8 | the accident or the question, with somebody. The question is on the first frame |
| 6..8 | the dive |
| 8..32 | the harm, in steps of 4 to 6 beats: how it is held, what breaks it, what escapes, why it does not stop by itself. One verb per part |
| 30..32 | the breath: pad and heartbeat |
| 32..38 | outside again: the test or the treatment |
| 38..54 | the cure, with the same frames as the harm, played the other way: what was cut is tied. A counter that fills satisfies |
| 54..60 | what to do, in one line, and what not to do |
| 60..64 | the first scene has already begun. Draw 60..72 as ONE shot and show it from two places (`retimed`): the last frame is then followed by the first with no difference |
- The song tells the same: minor and behind a filter while the harm works, major and open with the medicine.
- Everything small has a face that says what it feels: a cell in fear explains a haemorrhage without a word.
- Signs with `v.sign(..., bare=True)`: letters without a card. Put behind them blood or tissue, not the net or the cells: letters over gold threads are not read.

## Honesty, which here matters more
- Research first (`vf-research`): World Health Organization, reviews in PubMed Central. Every claim of a sign is in research.md, and what the drawing simplifies too.
- **Say which venom, wound or disease it is.** A viper breaks vessels; a cobra acts on nerves. "This venom", never "venom".
- What cures and what repairs are different: an antivenom stops the venom, the body rebuilds the tissue. Do not promise that damage is undone, and do not give days if the source does not.
- First aid comes from the WHO or a national health service, and never a dose. If what people believe is dangerous (to tie, cut or suck a bite), show it crossed out.
- Blood, not gore: cells, not open flesh of a person. No real patient.

Other subjects with the same pieces: a cut that closes (skin, platelets, fibrin, crust), an infected wound (germ, white), a bruise and its colours (gap, spill, tissue), a vaccine (antibody, germ), a nosebleed (vessel, gap).
