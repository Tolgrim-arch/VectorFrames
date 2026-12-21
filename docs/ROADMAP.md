# Roadmap

Priorities come from user feedback. On the PixelAI spot the sound was the strongest part; afterwards, scripts and
storyboards were found superficial.

## 1. Storyboard system (highest priority)
- Done: executable `storyboard.md` (`storyboard.py`), actors (`actor.py`), camera moves, transitions, animatics, and storyboards drawn
  with the final pieces (`boards`).
- More transitions (mask wipe) and rack focus between two elements.

## 2. Storytelling
- Done: evidence review (`docs/research/STORYTELLING.md`) and rewritten script and storyboard skills.
- Done: storytelling, scriptwriting and review skills, with gates that need evidence (`docs/SKILLS.md`).
- Record published results per project and compare them with the design used.

## 3. Motion
- Done: movement along a path, strokes that draw themselves, still clips.
- Animated clips and mattes, motion blur, a text animator per character, and repeaters.
- Shape morphing between paths with matching point counts.

## 4. Sound
- Beat detection when the user adds music: snap cuts to beats.
- Per-scene ambience changes (crossfaded beds).
- More SFX presets authored in SFX Studio and imported through `export_reference.ts`.

## 5. Quality gates
- Done: text inside the safe area, size, contrast and collisions (`layout.py`).
- Try the workflow in Codex and Antigravity.
