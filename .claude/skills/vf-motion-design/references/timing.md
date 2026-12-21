# Timing, spacing and weight

**Timing** is how long; **spacing** is how the distance is distributed over that time. The same 0.5 s can be a stone, a feather or a machine.

| Intention | Spacing | In VectorFrames |
|---|---|---|
| Arrives and settles (most entrances of objects) | fast, then very soft | `(0.16, 1, 0.3, 1)` or `"snappy"` |
| Moves from one place to another by its own decision | slow, fast, slow | `"smooth"` or `(0.6, 0, 0.2, 1)` |
| Falls, is pulled, leaves | slow, then accelerates, and ends at full speed | `"in"` |
| Machine, light, time, reading | constant | `"linear"` |
| Heavy thing that starts to move | long resistance | `(0.8, 0, 0.3, 1)` with more duration |
| Swap, blink, print, switch | none: from one frame to the next | `"hold"` |
| Rubber, toy, joke | goes past and returns | `"back_out"`, `"punch"` |

**Durations** as a starting point at 30 fps: a switch 1–2 frames; a small object 0.2–0.35 s; a medium one 0.4–0.6 s; a big or heavy one 0.7–1.2 s; a change of atmosphere 1.5–4 s. Bigger and heavier takes longer. Exits are shorter than entrances. The time in which something must be *read* starts when it stops.

**Impact.** What gives force is the contrast: slow approach, one empty frame, contact, everything still for 3–5 frames, and then consequences (dust, a thing that moves a little, a sound). A shake with no contact is noise.

**Anticipation.** A small opposite movement, 0.1–0.25 s, before a quick action, so that the eye is there when it happens. Things without will don't anticipate: a falling box does not take a run-up. Something else can announce it (a shadow, a creak).

**Arcs.** Living things and thrown things travel in curves; machines and screens in straight lines. `x, y, rotation = along("M100 1400Q540 700 980 1300", (0, 0), (0.8, 1, "smooth"))` moves along a path.

**Follow-through.** What is attached arrives later: string, cloth, liquid, antenna. Delay 0.05–0.12 s and soften more. It is worth more than an overshoot on the main body.

**Stillness** has a duration too. After a revelation, 0.6–1.2 s with nothing new. If you are afraid of it, the image is not good enough yet.

```python
door.x = keys((t, 0), (t + 0.9, 420, (0.8, 0, 0.3, 1)))          # heavy: resists, then goes
dust.opacity = keys((t + 0.9, 0), (t + 0.93, 0.5), (t + 1.9, 0, "out"))   # consequence of the stop
label.opacity = keys((t2, 0), (t2 + 0.001, 1, "hold"))            # printed, not faded
```
