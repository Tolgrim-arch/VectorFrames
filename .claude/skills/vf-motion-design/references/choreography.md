# Several things, one gaze

**Order.** One movement leads. The rest wait, or support it with less distance and contrast. If two must happen at once, let them be the same movement (a common cause).

**Overlap.** Starting B when A is at 70–80 % gives flow; starting when A has finished gives clarity and a step-by-step feeling; starting together gives a hit. Choose by meaning.

**Groups.** Equal delays between equal items look like a slide. Give the group a cause: a wave that crosses, gravity, a hand that sweeps, order of distance to the event. Vary delay and duration a little with a fixed seed, or bring them in all at once: often the best choice.

**Transformation.** Decide what is preserved (position, shape, colour, line) and let the viewer hold on to that while the rest changes. `Path(d=, to=, morph=)` turns one outline into another; for complex drawings, make both shapes coincide in silhouette at the cut, draw the new one with `draw` over the old, cover and uncover with something of the scene, or change the content within a still clip.

**Lines that draw themselves** (`Path(draw=...)`): speed follows the hand or the thing it represents. A route slows down at curves; a beam of light arrives nearly at once; a signature accelerates.

**Camera and object.** Both moving at the same speed cancel out. Let the camera be late to follow (0.1–0.2 s), or already waiting. Parallax: far planes move a fraction (0.2–0.5) of the near ones.

**Exits.** Things leave for a reason: pushed by what comes in, pulled, turned off. If something only fades because its turn has finished, a cut was better.

**Life without fidgeting.** In a long still image one slow thing is enough: light that moves over an object, breath, a shadow, dust in the beam. Very slow, almost under notice, and with a cause in the scene.

**Characters** (`Actor`): change attitude in the whole body before the face. Hold a pose long enough to be read. `move`, `act` and `express` accept times from `s.T`. An action's peak lands at the time you give; its anticipation goes before. Not every line needs a gesture: a character who listens is acting.

**Common faults and their cause**
- *Floats*: everything uses the same soft curve. Give things weight; use `in` for falls.
- *Robotic*: linear, or perfectly simultaneous.
- *Nervous*: constant drift or wiggle, too many small movements.
- *Template*: pop, pop, pop with equal delay.
- *Late*: the image reacts after the word. Put the *result* on the word and start earlier.
