# The 49 presets as raw material

`python -m vectorframes sfx list` describes them all. They are synthesised: pitch, length, seed and reverb change what they are. Think of the *material*, not of the name.

| You need | Start from | Change |
|---|---|---|
| Heavy contact, closing, dropping | `thud`, `landing`, `punch` | `pitch=-4..-9` for size; low `gain` for distance |
| Mechanism, slot, lock | `click`, `switch`, `unlock`, `tick` | two layers with 20–40 ms between them |
| Paper, cloth, sliding | `slide`, `hover`, `swish` | `length=0.6`, low gain |
| Air, passage of something large | `whoosh`, `sweep-down` | long and low, aligned `peak` to the closest point |
| Machine that turns off | `sweep-down`, `cancel` | `length=1.5..2`, `pitch=-7`, then real silence |
| Tension that is hardly noticed | `reverse`, `riser` | `gain=0.2..0.3`, `align="end"`, and end in nothing |
| Screen, interface | `tap`, `blip`, `toggle` | one per interaction that the story needs |
| Failure | `error`, `glitch`, `cancel` | once; the second time it is a joke |
| Clarity, relief | `confirm`, `heal`, `success` | very low, after the pause |
| Arcade world | `coin`, `pickup`, `jump`, `level-up`, `laser` | only if the picture is from that world, or for irony |
| Great impact | `cinematic-hit`, `explosion`, `crash` | one per video, with silence before it |

**Progressions.** `design.ladder([t1, t2, t3], "tick")` climbs a major scale: reward that grows. Useful for real accumulation (units that add up, steps solved). For the opposite, add cues with descending `pitch`.

**Motif.** Same preset, same `seed`, `vary=False`, changing only one parameter with the story: `design.add(t, "blink", vary=False, seed=3, pitch=-2)`.

**Ambience** is a place: `Ambience(root_hz=, level=, brightness=)`. Dark 0.1–0.25; bright 0.4–0.6; level 0.02–0.05. It lasts the whole video: if the silence of the turn needs it to disappear, do without it, or make the ambience with long, low cues that end there.
