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

Keep a **question ledger**: | question | opens (word, t) | closes (word, t) |. Between the hook and the payoff there is
always at least one row open. If there is a gap, move a reveal later or plant the next question earlier.

## 3. Style bible
- **Identity** from `projects/CHANNEL.md`: recurring character, palette and running detail.
- **Palette**: one background family, one primary accent, one secondary, one warning, neutral text; text contrast
  ≥ 4.5:1. Colour carries meaning: the problem has its colour, the solution another, and the switch happens at the turn.
- **Typography**: one display face plus a captions preset (`bold_pop`, `clean`, `neon`). Hero words 120–160 px,
  captions 84–104 px, labels 40–56 px.
- **Safe area (1080×1920)**: key content y 250–1450, x 60–960; captions near y 1450–1550; bottom 350 px and right
  120 px clear for the platform UI.
- **Motion language**: how the protagonist moves (heavy, nervous, proud) and one signature move.

## 4. Scenes
```
### Scene N — <name> · "<start word>" → "<next start word>" (<t0>–<t1> s) · energy <1–5>
- Joint: BUT | SO (why this scene follows the previous one)
- Change: <state at the start> → <state at the end>
- Viewer is waiting for: <question open during this scene>
- Frame: shot size (extreme close-up | close | medium | wide), hero element and position, background
- Action: what the protagonist does, on which word; anticipation → action → reaction
- On-screen text: <exact text> on "<word>" (must add something to the voice)
- Camera: <move and why>
- Transition out: <type and why>
- Captions: preset, 1–2 hero words
- Sound: <sfx preset> on "<word>" (start | peak | end), ambience, silence
```
**A scene where nothing changes gets cut or merged.**

### Acting
A shape becomes a character through reaction. Show it noticing (0.2–0.3 s hold), then reacting. Use two or three
expressions swapped on the word, squash on landing, a tilt for doubt, stillness for shock.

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
- **Mute test**: read only the Frame and Action lines. Is the story still understood?
- **Swap test**: could two middle scenes trade places unnoticed? Then they aren't causally linked.
- **Ledger test**: is a question open at every moment?
- **Pair test**: do the first and last frames look like before and after?
- **Repeat test**: does it differ from the last two videos in engine, hook and visual thread?

## Hand-off
Show the user the five visual-story lines, then a table: scene, t0–t1, cut word, energy, change, hero element,
transition, sound. Name the weakest scene yourself and propose an alternative. Ask for changes (gate 2).
After approval, implement with `vf-video-build`.
