---
name: vf-storyboarding
description: Use after the voice-over is delivered and `vectorframes intake` has written words.json, to write storyboard.md for a VectorFrames vertical video - style bible, palette, typography, scene list timed on real words, camera, transitions, captions and sound cues.
---

# Storyboarding for VectorFrames

The storyboard is the contract between the script and the code. Every time in it comes from
`words.json` (word-level timestamps), so the visuals land exactly on the voice.

## Read first
- `script.md` beats and `words.json`: list the words that start each beat; those are the cut points.
- Pace: count words per second of each beat. Above 3 wps means fast cuts (1–2 s); below 2 wps means hold
  and use camera motion to keep energy.

## Style bible (top of storyboard.md)
- **Palette**: 1 background family, 1 primary accent, 1 secondary accent, 1 warning color, plus neutral text.
  Keep contrast ≥ 4.5:1 for all text. Default look is lineless flat vector.
  Examples: tech = near-black #0b0f14 + neon #39ff88 / cyan #00e5ff / magenta #ff2bd6; warm brand =
  cream #fff4e2 + coral #ff6b5a + mint #3ccfa5 + ink #1d1b2e.
- **Typography**: one display face (Inter 900, or JetBrains Mono 800 for tech) + captions preset
  (`bold_pop`, `clean`, `neon`). Hero words 120–160 px, captions 84–104 px, labels 40–56 px.
- **Safe area (9:16, 1080×1920)**: key content between y 250–1450 and x 60–960. Captions near y 1450–1550.
  Keep the bottom 350 px and the right 120 px clear (platform UI).
- **Motion language**: one signature move repeated (e.g., pop with `punch` ease, pixel build, slide + overshoot).

## Scene list (one block per scene)
```
### Scene N — <name> · <start word> → <next scene's start word> (<t0>–<t1> s)
- Beat: hook | tension | reveal | proof | payoff | CTA
- Visual: what is on screen; the hero element and where it sits (x, y)
- On-screen text: <exact text> (appears on "<word>")
- Camera: static | push-in 1.0→1.15 | drift | shake on "<word>" | whip
- Elements in on: "<word>" → <element> (<ease>)
- Transition out: hard cut | flash | whip pan | match cut | zoom through
- Captions: preset, keywords to hero
- Sound: <sfx preset> on "<word>" (align start|peak|end), ambience level, ducking
```

## Rules of thumb
- Scene length 1.5–6 s; never hold a static frame over 2 s without motion (camera drift, wiggle, loop).
- Something new must appear every 0.7–1.5 s in the hook and in proof montages.
- First frame must already be interesting (it is the thumbnail and the swipe decision).
- Reveal the product name visually on the word itself; reinforce benefits with icons or demo, not text walls.
- Show, don't caption: on-screen text adds information (labels, numbers), it doesn't repeat the voice.
- Transitions carry energy: a whoosh peak on every cut; a riser ending on the reveal; flash or whip
  only on high-energy cuts (≤ 1 every 3 s).
- Rewards climb: consecutive checks, pops or items get a rising pitch ladder (`SoundDesign.ladder`).
- The end card holds ≥ 2 s with the CTA readable; the last line can loop back into the first frame.
- Story arc check: does each scene answer "why should I keep watching?" If not, cut it or add a turn.

## Hand-off
Finish with a table: scene, t0, t1, cut word, hero element, transition, sound. Then ask the user for
changes (gate 2). After approval, implement with `vf-video-build`.
