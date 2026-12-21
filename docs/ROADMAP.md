# Roadmap

Priorities come from user feedback on the PixelAI spot. The sound was the strongest part. Animation and
storytelling need a more polished storyboard system.

## 1. Storyboard system (highest priority)
- A machine-readable storyboard (`storyboard.md` with a YAML block per scene) that `video.py` consumes directly:
  scene windows from cue words, element entrances, camera moves and transitions declared, not hand-coded.
- A library of scene templates for recurring beats:
  - hook (problem shot, glitch, bold question);
  - reveal (logo build);
  - feature montage;
  - proof (checklist, before/after split);
  - CTA end card.
  Templates must offer variants: YouTube denies monetization to channels that look template-made
  (`docs/research/STORYTELLING.md`).
- Transitions as first-class objects (whip pan, zoom-through, match cut, mask wipe), each paired with its
  matching SFX automatically.
- Camera language presets: push-in, drift, shake on a word, rack between two elements.

## 2. Storytelling
- Done: evidence review (`docs/research/STORYTELLING.md`) and rewritten script and storyboard skills.
- Script linter: hook length, words per minute, words that ask for comment bait, whether the product is
  named by 15 s, CTA present.
- Story-arc check across the storyboard: does every scene end with a reason to keep watching?
- A catalogue of hook and CTA formulas with examples, per platform and per language.

## 3. Motion
- Motion paths (move along a `Path`), track mattes and masks, motion blur, a text animator per character,
  and repeaters.
- Shape morphing between paths with matching point counts.

## 4. Sound
- Beat detection when the user adds music: snap cuts to beats.
- Per-scene ambience changes (crossfaded beds).
- More SFX presets authored in SFX Studio and imported through `export_reference.ts`.

## 5. Quality gates
- Automatic checks on review sheets: text inside the safe area, minimum contrast, caption collisions.
