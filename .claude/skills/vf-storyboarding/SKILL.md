---
name: vf-storyboarding
description: Use after the voice-over is delivered and `vectorframes intake` has written words.json, to write storyboard.md for a VectorFrames vertical video - visual story and thread, tension curve, scenes timed on real words, camera, motivated transitions, captions and sound cues.
---

# Storyboarding for VectorFrames

The storyboard is the contract between script and code. Two things make it good: the pictures tell a story of
their own, and every time in it comes from `words.json`.
Evidence and sources: `docs/research/STORYTELLING.md`.

## 1. Visual story (before any scene list)
Write these five lines at the top of storyboard.md:
- **Logline**: who wants what, what is in the way, how it ends.
- **Visual thread**: one object or character present in most scenes that *changes* (broken → clean → moving → alive).
- **First and last frame**: a pair. Same composition, opposite state. It lands the payoff and makes the loop work.
- **Signature shot**: the one image people would send. Give it the most time and the best animation.
- **What pictures say that the voice doesn't**: a reaction, a joke in the background, a consequence.

If each picture just shows the noun being spoken, it is an illustrated list. Start again from the thread.

## 2. Tension curve
Give each scene an energy from 1 to 5 and look at the sequence. Moderate intensity with contrast holds attention
better than constant intensity.
- No more than two scenes in a row at the same level.
- One low point (1–2) just before the reveal: fewer elements, slower camera, ambience only.
- The peak is the payoff, not the middle montage.

Fill in `Question` for every scene; `vectorframes check` prints when each one opens and closes. Between the hook and
the payoff one is always open. If there is a gap, move a reveal later or plant the next question earlier.

## 3. Style bible
- **Identity** from `projects/CHANNEL.md`: recurring character, palette and running detail.
- **Palette**: one background family, one primary accent, one secondary, one warning, neutral text; text contrast
  ≥ 4.5:1. Colour carries meaning: the problem has its colour, the solution another, and the switch happens at the turn.
- **Typography**: one display face plus a captions preset (`bold_pop`, `clean`, `neon`). Hero words 120–160 px,
  captions 84–104 px, labels 40–56 px.
- **Safe area (1080×1920)**: key content y 250–1450, x 60–960; captions near y 1450–1550; bottom 350 px and right
  120 px clear for the platform UI.
- **Motion language**: how the protagonist moves (heavy, nervous, proud) and one signature move.

## 4. Scenes: this block is executed
The engine reads it, so spelling matters. Quoted words must be said during that scene.
```
### Scene 2 — storm · "<first words of the scene>"
- Joint: BUT                      (SO | BUT; "-" in scene 1)
- Energy: 4                       (1-5)
- Change: hopeful → scared
- Question: <what the viewer is waiting to know>
- Shot: close                     (wide | medium | close | extreme)
- Focus: 540, 900                 (point the camera zooms on)
- Camera: push-in; shake on "<word>"
                                  (push-in pull-out drift-left drift-right rise sink hold; shake/punch on a word)
- Acting: angry; jump on "<word>"; <other actor>: sad on "<word>"
- Text: "<ON SCREEN>" on "<word>" (top)   (top | center | bottom; must add something to the voice)
- Transition out: cut             (cut match flash zoom-in zoom-out, whip-/slide- left right up down)
- Sound: riser on "<word>" (end); explosion on "<word>" (peak)   (any SFX preset; "loud" skips ducking)
- Background: #101418
- Hold: 2                         (last scene only: seconds after the last word)
- Frame: / Action: / anything else is a note for you and the user
```
Expressions: neutral happy sad crying angry shocked doubtful proud determined tired.
Actions: jump startle shiver nod refuse squash push lean-in droop puff-up drop-in. Moods carry over between scenes.
Whips, slides and zooms already bring their whoosh; don't add it under `Sound`.

**A scene where nothing changes gets cut or merged.**

### Acting
A shape becomes a character through reaction. Show the cause first and the reaction
0.2–0.3 s later. Two or three expressions per scene at most, each on the word that causes it. A product, logo or
object can be the actor: give `Actor` any body.

### Camera: move for a reason
Push in as pressure or interest grows; pull back to reveal scale; shake only on impact; hold still for a joke
or a shock. Change shot size between consecutive scenes, or the cut looks like a mistake.

### Transitions follow the story
- **SO** (consequence): match cut, slide or continuous camera. The energy flows on.
- **BUT** (reversal): hard cut, sudden silence or a colour flip. The energy breaks.
- Flash or whip at most once every 3 s and never as the default.

### Pace
- First frame already shows the problem, fully drawn. No fade-in, no logo.
- Something new every 1–1.5 s during the hook. Afterwards scenes run 1.5–6 s, following the tension curve.
- Nothing stays completely frozen for more than 2 s unless the stillness is the point.
- Payoff frame holds ≥ 1.5 s. The CTA shares it or follows for ≤ 2.5 s, then cuts to the loop.

### Stay buildable
The engine animates position, rotation, scale and opacity, with camera, flashes and hard on/off swaps. Shape morphing,
masks, motion blur and motion paths don't exist yet. Use swaps and pops, or say the engine needs the feature.

## 5. Tests before gate 2
Run `python -m vectorframes check projects/<slug>` and fix every error. Then run
`python -m vectorframes animatic projects/<slug>` and LOOK at the sheets: stand-in actors play the scenes with the real
timing, camera and text. If the story doesn't work with grey blobs, artwork won't save it.
- **Mute test**: read only the Frame and Action lines. Is the story still understood?
- **Swap test**: could two middle scenes trade places unnoticed? Then they aren't causally linked.
- **Ledger test**: is a question open at every moment?
- **Pair test**: do the first and last frames look like before and after?
- **Repeat test**: does it differ from the last two videos in engine, hook and visual thread?

## Hand-off
Show the user the five visual-story lines, then a table: scene, t0–t1, cut word, energy, change, hero element,
transition, sound. Attach the animatic sheets. Name the weakest scene yourself and propose an alternative. Ask for changes (gate 2).
After approval, implement with `vf-video-build`.
