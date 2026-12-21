# Roadmap

Priorities come from user feedback on the PixelAI spot. The sound was the strongest part. Animation and
storytelling need a more polished storyboard system.

## 1. Storyboard system (highest priority)
- Done: executable `storyboard.md` (`storyboard.py`), actors (`actor.py`), camera moves, transitions paired with
  their sound, and animatics.
- A library of scene templates for recurring beats:
  - hook (problem shot, glitch, bold question);
  - reveal (logo build);
  - feature montage;
  - proof (checklist, before/after split);
  - CTA end card.
  Templates must offer variants: YouTube denies monetization to channels that look template-made
  (`docs/research/STORYTELLING.md`).
- More transitions (mask wipe) and rack focus between two elements.

## 2. Storytelling
- Done: evidence review (`docs/research/STORYTELLING.md`) and rewritten script and storyboard skills.
- Done: `vectorframes check` for scripts and storyboards; `render` stops on its errors.
- Record published results per project and compare them with the engine and hook used.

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
