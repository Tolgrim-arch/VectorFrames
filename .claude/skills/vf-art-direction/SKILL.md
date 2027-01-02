---
name: vf-art-direction
description: Use before drawing anything to give a video its visual identity, concept, palette, type, light, composition. Also when a video looks generic or AI-made. Produces art.md and look.py.
---

# Art direction

Decide how this video's world looks and why it could not look otherwise. Then draw two to four frames of it before anything is animated.

## When the user named a style
brief.md says `- Style: <name>`. Then `python -m vectorframes styles <name> --project <slug>` decides how things are drawn, and its look.py is already in the project. What follows still
decides what is seen: the idea, the staging, the motif, the places and what each colour means in this story.

## When the user did not name a style
**If people are seen, they are of vector-irasutoya** (`vf-characters`), whatever the rest of the look: the user decided it. Somebody known is a caricature that is recognised, and a real person without a known face is the blue `unknown`, never a generic role. Never propose `vecinos`: they do not like it, and it is only for who asks for it by name.
Before inventing a look from plain shapes, run `python -m vectorframes styles` and `python -m vectorframes tools`. Each built-in style has a clear strength (`vector-irasutoya` for warm, straight-faced explainers; `pixelbeat` for silent beat-synced machines). Either adopt the style that fits (`python -m vectorframes styles <name> --project <slug>`), or **combine pieces and finishes from more than one style** with ready-made tools (`vf-places` for settings with real light, `vf-giant-props`, `vf-maps`, `vf-timelines`, `vf-motion-fx`, textures, finishes) so the video uses the engine's best craft instead of starting from bare rectangles and ellipses.

## From the story to an image
1. **Collect what the topic already looks like**: its objects, places, documents, materials, era, instruments, maps, packaging, interfaces. A video on lighthouses has charts, lenses, fog signals and logbooks.
   That vocabulary is more original than any "style".
2. **Find the visual idea**: one sentence that contains a picture and carries the story's change. "The whole video happens on one receipt that keeps getting longer."
   "Everything is lit by the same lamp, and it is running out." If your sentence would fit another topic, keep looking (`references/concept.md`).
3. **Choose the language that suits it** (`references/visual-languages.md` for what each one says, `references/styles.md` for some thirty recipes with the functions that build them), and bend it. Never "modern and clean": that describes nothing.
4. **Give every colour a job**. Colour changes when the story changes, not when the scene does.
5. **Name the motif**: one element that returns transformed. Continuity comes from there.
6. **Write what you refuse**: the look that this topic invites from any generator, and your replacement.

## Defaults that need a reason
Dark background with neon accents. Extra-bold type in capitals. Rounded cards. Decorative gradients. Floating particles. Everything centred. Generic icons (gear, rocket, light bulb, shield). A character with eyes for
every concept. A title at the top with an object below it, scene after scene. Each one can be right; none is right by default. If two of them appear in your art.md, write why in `Refused defaults`, or change them.

## First on paper
Write art.md, then go to `vf-storyboarding` and write the storyboard. Both are reviewed together (`critique <slug> plan`) before the first drawing: an idea that does not hold
the whole film in words will not hold it in pictures. Come back here for the styleframes when that gate has passed.

## Styleframes: prove it
In `look.py` write the palette, the type and the *reusable pieces* as functions, and `STYLEFRAMES` with 2 to 4 frames that show the range: the opening image, the densest moment, the quietest one or the ending. They are finished
pictures, not tests of a corner. Then:
```
python -m vectorframes look <slug>      # review/look.png: large, in grey, and at thumbnail size
```
Open the image and look at it as if someone else had made it:
- **In grey**: is there still one thing that the eye reaches first? If not, the hierarchy depended on hue.
- **As a thumbnail**: do you know what it is?
- **Without its text**: does the picture still say something?
- Is anything there because the space looked empty? Remove it, and make what matters bigger.
- Do the frames differ in scale, density and where the weight sits, while clearly sharing a world?
Then do the pass of `references/polish.md`, which removes what makes an image look machine-made. Correct and render again. Expect several rounds: the first version is nearly always timid in scale and too evenly spread.

`references/vector-craft.md` has what the engine can draw, its real limits and how to get depth, light and texture. `references/composition.md`, `references/colour.md` and `references/type.md` go deeper into each decision.

## Deliverable: art.md
Idea · Palette (`- #RRGGBB role: meaning`) · Type · Shapes and light · Composition · Motion character · Motif · Refused defaults. Write it as instructions that another person could draw from. "Elegant and dynamic" cannot be drawn; "objects
are flat silhouettes with one hard shadow at 45°, never outlined" can.
