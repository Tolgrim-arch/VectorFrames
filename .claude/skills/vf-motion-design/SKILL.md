---
name: vf-motion-design
description: Use after the storyboard is drawn and reviewed, to animate the scenes of a VectorFrames video - timing, spacing, easing, weight, anticipation, choreography, stillness - so that each movement says something and nothing bounces by default. Also when an animation feels cheap, robotic, floaty or like a slide deck.
---

# Motion design

Movement tells what a thing weighs, what pushed it, and what matters now. A thing that moves without having been pushed looks like a template.

## For each scene
1. Read `Happens`. List the events in order, with their causes. That is the choreography; there is nothing to add yet.
2. For each event decide: **who starts it, how heavy it is, how it stops**. Those three answers give duration, curve and distance (`references/timing.md`).
3. Decide what stays still. Movement is only seen against stillness.
4. Place the important instant on its word with `s.T("word")`, and what prepares it *before* that word.
5. Look at it in consecutive frames:
```
python -m vectorframes preview <slug> --from 3.0 --to 3.8 --count 10    # projects/<slug>/build/sheet.png
```
   Spacing is visible there: equal gaps = mechanical; gaps that shrink = settling; one big jump = impact. Check the entry, the main event and the exit of every scene that has movement.
6. Remove a movement, and look again. If nothing was lost, leave it out.

## Not by default
Overshoot, bounce, elastic, wiggle, shake, continuous drift, idle loops, items that pop in one after another, everything fading in from below. Each has a meaning (rubber, nervousness, impact, breath, a list). Use it when you mean that. `punch`, `back_out`, `elastic_out` and `bounce_out` say "toy". `pop_in` too.

## The world's character
art.md says how this world moves. Turn it into two or three curves and a range of durations, define them in look.py (`EASE = (0.2, 0, 0, 1)`), and use them everywhere. A world of stone, paper or light has its own way of starting and stopping; a coherent repertoire is what separates design from a pile of effects.

## Judge the whole
- With the eyes half closed: is there one thing moving at each moment, and is it the one that matters?
- Are there differences? Fast after slow, small after big, a real stop before the turn.
- Does something move just because the scene seemed empty? Then the problem is the composition: go back to the storyboard.
- Does the end of each movement deliver the eye to the next one?

`references/timing.md` has weights, curves and numbers. `references/choreography.md` covers several elements, camera, transformations and characters. `references/moves.md` is the repertoire: named moves with their code, meaning and trap, and how to write the
movement language of a film in five decisions.
