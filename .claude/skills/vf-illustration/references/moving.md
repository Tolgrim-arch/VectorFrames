# Drawings that move

Good movement starts in the drawing: separate what will move, and put the origin of each `Group` in its joint (shoulder, hinge, stem, wheel axis). The poses at the ends must be good still pictures. Timing and choreography: `vf-motion-design`.

**A living still** (loop of 4 to 6 s) needs two or three movements, not ten: one principal (she looks up, the kettle steams), one secondary that follows it, one of the air. Different durations, so that they do not beat together. The rest stays still.

**What makes it alive**
- Eyes before head before body. Hand after forearm after arm. `follow(anim, 0.08)` for what hangs: hair, scarf, tail, antenna.
- Anticipate a quick action (0.1 to 0.2 s the other way) and let it pass its end and return.
- Weight: heavy starts late, moves little and shakes the floor (`dust`, a camera shake); light arrives at once and floats.
- Arcs. Almost nothing alive moves in a straight line: `along(d, ...)`.
- Leaves, flags and grass: the base leads, the tips arrive later and lower. A gust crosses the picture from one side.
- Wings: downstroke 40 % of the time, the rise folded (`scale_y` smaller), tips late, the body rises when the wings go down.
- Water, smoke and clouds: slow, constant, never in step.
- Machines: linear or stepped, with a stop. If everything has the same soft ease, nothing has a material.

**Effects need a cause** on the same frame: sparks from the blow, dust from the landing, confetti from the win. Once.

**Transformations.** `Path(d=A, to=B, morph=...)` between closed outlines that share something; best with similar silhouettes. Colour with `colours(...)`: from day to night, from healthy to ill.

**For a loop**, the last frame is the first: use `loop(...)`, `wave(period, amp, phase=, base=)` with periods that divide `duration` exactly, or `formula(lambda t: ...)` for any other function of the time; blinks and breath already hide the join.

**A thing on a body** follows it: `x, y = ana.anchor("mouth")` (style vector-irasutoya), or `where(figure, id, t)` of `vectorframes.anchor` for any piece inside groups. In a hand: `.hold(thing)`. Eating: `.eat(ramen("bowl"))`. Never draw a tool that nobody holds.

**For the web**: 200 KB is comfortable. The size comes from the number of things that move at the same time, not from what is still. Remove movement that nobody notices. Check the six moments of the study sheet, then open the `.svg` in a browser.
