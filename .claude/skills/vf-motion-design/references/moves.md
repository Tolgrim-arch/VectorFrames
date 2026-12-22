# A repertoire of moves

Most of these are one call in `vf-motion-fx` (`python -m vectorframes moves`); here is what they mean and how they are built.

Named moves with how to build them here, what they mean, and the trap. Choose from the meaning. Imports: `from vectorframes.motion import ...`; signatures in `vf-video-build/references/kit.md`.

## First, the language of this film (write it in look.py)
Five decisions, and then every scene obeys them:
```python
EASE, HEAVY = (0.2, 0, 0, 1), (0.8, 0, 0.3, 1)   # one family: how things arrive, and how heavy ones do
BEAT = 0.4                                        # base duration; others are ×0.5, ×1, ×2, ×3
STEP = 0.06                                       # delay between things that come together
# Transition family: covered by the paper. Intensity: 2 of 5, except the signature shot.
```
Character → numbers: *calm* 0.6–1.2 s, sine and expo_out, no overshoot · *precise* 0.25–0.5 s, sharp start and long landing · *playful* 0.3–0.5 s, `spring(0.25)` and squash · *mechanical* linear and `steps`, stops dead · *raw* cuts, `on_twos`, `hold`.

**One film, not slides.** One stage that persists: what is there at the start of a scene comes from the previous one. Between two states of the same thing there is a path, never "fades out, fades in".
**One wow.** A single moment gets the complicated choreography. The rest makes it possible by being quiet.

## Entrances
- **Rise from an edge**: text comes up from behind its own line. `rise(SplitText(..., mask=True), t)`. Editorial, sure. Trap: used for every text in the video.
- **Draw, then fill**: outline with `draw`, then the colour with opacity 0.15 s later. The hand that thinks. Trap: slow outlines of things nobody is waiting for; 0.4–0.8 s.
- **Grow from the cause**: scale from the point where it is born (put the origin of the Group there), not from its centre.
- **Assemble**: parts travel short distances to their place, ordered from the structure to the detail: `spread(n, t, 0.5, origin="center")`. Trap: parts that come from outside the frame, spinning.
- **Uncover**: something opaque leaves and the thing was already there. The most elegant and the cheapest.
- **Already there**: cut to it. Usually the best.

## Text
- **Word on its word**: `for p, w in zip(split.parts, words): p.opacity = keys((s.T(w), 0), (s.T(w) + 0.08, 1))`. Trap: with captions doing the same thing below.
- **Typed** (`typed`, `by="char"`): only for what somebody writes.
- **Rolling figure** (`counter`): 0.6–1.2 s, fast and then a long landing, stops exactly. Mono or tabular digits. Trap: counting a figure whose size does not matter.
- **One word changes** and the sentence stays: the strongest typographic move there is. Mark it with colour, once.
- **Weight as meaning**: the word that crushes the others occupies their space; the rest give way *before* it arrives.

## Transformations
- **Morph**: `Path(d=A, to=B, morph=keys((t, 0), (t + 0.6, 1, "smooth")))`. Says "it is the same thing". Works between single closed silhouettes of similar mass; design both with it in mind. Trap: complex to complex passes through mud: simplify the two ends, or hide the middle with speed.
- **Match on shape**: the circle of a coin is the circle of a clock at the cut. Same place, same size.
- **Split and multiply**: one becomes three, all from the same point; then the three are read as "its" parts.
- **Zoom through**: the camera enters a detail that is already the next scene. Trap: needs the inner scene drawn small beforehand.

## Mechanisms
- **Exploded view**: parts rise in order along one axis, `z` proportional to their level; guides after; names last; it closes faster than it opened.
- **Domino**: B starts when A *touches* it, not at a fixed delay. `tl.to(b, ..., at="<0.18")`.
- **Counterweight**: something goes down because another goes up: `b.y = follow(a.y, 0, gain=-1)`.
- **Valve**: constant flow, a piece closes, things pile up. The accumulation tells the problem without words.

## Camera
- **Follow late**: 0.1–0.2 s behind the subject, then it catches up. **Reveal by moving back**: what seemed the whole was a part. **Whip**: 4–6 frames, only between places with the same direction. **Hold**: when the image is good, do not touch it.
- **Parallax**: far 0.2, middle 0.5, near 1 (`pixelscape(pan=)` does it).

## Life
- **Follow-through** `follow(lead, 0.08, gain=1.1)` for what hangs. **Lean** `drag(card.x, -0.012)` tilts what is carried, in proportion to its speed. **On twos** `on_twos(anim)` for paper, puppets and pixels; never for the camera.
- **Breath**: 1–2 % of scale over 3–4 s, `sine_in_out`, in one element. **Settle**: after an impact, everything still 4 frames, then only the light thing trembles.

## The hand of the author
A giant hand takes a thing away, brings the true one, puts someone in their place, presses, flicks (`BigHand`; skill `vf-giant-props`). It says "somebody decides this". Trap: the hand as a transition for everything; one or two scenes, at the turn of the story.
With a thing in the hand, or the thing alone, the gesture has a verb: write (`BigPencil`), rub out (`BigEraser`), take what is yours (`BigMagnet`), look closely (`BigLens`): the same skill.

## Time
Time goes by when something rolls, not when a caption says "years later": the figure on wheels, the tape that runs under a needle, the date that comes from the horizon (`Chronology`; skill `vf-timelines`). Rewinding it means "to understand this, back to". Trap: all the dates at the same pace; stop at the one that matters.

## The distance
The camera leaves one place and lands on another, or the globe turns with the plane (`WorldMap`, `Globe`; skill `vf-maps`). It says "far", "there", "all of them". Trap: travelling for its own sake; if the place does not change the story, cut to it.

## Exits
Pushed by what enters · shrinks to where it came from · its light is turned off · the camera leaves it behind · cut. Exits last 60 % of entrances and use `"in"` or `expo_in`.

## Traps that make it robotic
Everything with the same duration · the same delay between all · all properties with the same curve (let position lead and rotation or scale arrive 0.05 s later) · every start on a round second · moving, scaling, turning and fading at once · easing *out* of a thing that should hit · a move that ends exactly when the next begins.

*Ideas from [gsap-skills](https://github.com/greensock/gsap-skills) and [motion-skills](https://github.com/iart-ai/motion-skills) (both MIT), rebuilt for this engine.*
