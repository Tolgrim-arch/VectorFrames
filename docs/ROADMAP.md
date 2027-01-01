# Roadmap

Priorities come from user feedback. On the PixelAI spot the sound was the strongest part; afterwards, scripts and
storyboards were found superficial.

## 1. Storyboard system (highest priority)
- Done: executable `storyboard.md` (`storyboard.py`), actors (`actor.py`), camera moves, transitions, animatics, and storyboards drawn
  with the final pieces (`boards`).
- Done: iris and wipe transitions.
- Rack focus between two elements.

## 2. Storytelling
- Done: evidence review (`docs/research/STORYTELLING.md`) and rewritten script and storyboard skills.
- Done: storytelling, scriptwriting and review skills, with gates that need evidence (`docs/SKILLS.md`).
- Done: catalogue of hook formats, `hooks` to compare openings, methods of professional writers, `lessons` between sessions.
- Done: recipes (`recipes.py`): a request that names a medical, repository or news short begins from a film that works. Next: general culture and technology explained, if the user asks for them.
- Record published results per project and compare them with the design used.

## 3. Motion
- Done: movement along a path, strokes that draw themselves, still clips, relative timelines, text by letters, words or lines, morphing, held poses.
- Done: a library of ready movement (`moves.py`), shaders, soft mattes, blend modes, motion blur, deformation, puppets and bones, a 3D camera with rack focus, strokes and tricks (`vf-motion-fx`).
- Done: an open shutter for the whole film, living backgrounds, giant type and joins between scenes that are heard (`kinetic.py`, `kinetic_sound.py`, `vf-kinetic`), and `dissect`, which compares a film with a reference.
- Done: journeys with anticipation and bounce, rubber limbs, a shape that becomes others, letters with a body, characters and a liquid join (`elastic.py`, `vf-elastic`).
- Done: words bent on the beat of a song that exists, silhouettes that dance, render by scenes (`lyric.py`, `parts.py`, `vf-lyrics`).
- Paper collage with real pictures, in the language of `vf-kinetic`.
- Animated clips (video inside the video).

## 3b. Illustration
- Done: outlines, light, characters from the front, perspective, nature, charts, particles, SVG in and out, `draw`, `vf-illustration`; painted people; handmade finishes per element; faces and bodies by pieces; named styles (`styles/`), Vecinos and vector-irasutoya.
- Done: dogs, cats, rabbits, foxes, cows, pigs, horses and birds with their own movements, in vector-irasutoya. Animals in the other styles; characters from the front that sit and walk; text as outlines in exported SVG.

## 3c. Lit places
- Done: the technique, compared on one scene (`docs/research/BACKGROUNDS.md`), and `reference` to open and measure the pictures of the user.
- Done: a small crayon for whole places, and real 3D tried inside a HyperFrames video.
- Done: `places.py`, its 3D painter, five moments of the day, lamps, characters that stand and throw their shadow, `place`, the skill `vf-places`, a console shop and a noodle stall.
- Done: rooms with furniture (`place_rooms.py`), streets and temples (`place_streets.py`), Japanese signs as outlines (`place_signs.py`), layers that slide by themselves; a Japanese house, a train (stopped and moving), a temple, its bridge, a festival and three streets. All of them: `docs/PLACES.md`.
- Done: fronts one can look into and rooms lit all day (`place_shops.py`, `place_work.py`); a café, a convenience store, a laboratory, a hospital and a police station, outside and inside, and the set of the news.
- Done: a school, the room of a player, the office of a studio, a server room, ramen and sushi, a shop of clothes, a quiet neighbourhood, a park, firefighters, a factory, the woods and the sea (`place_play.py`, `place_food.py`, `place_town.py`, `place_nature.py`).
- Next: whatever the user asks for; the pieces of all of them are there to be combined.

## 4. Sound
- Done: videos without a voice in which every action falls on the music (`vf-pulse`, style `pixelbeat`), and `rhythm`, which measures it in any video.
- Done: machines ready to use (gears, chains, engines, pistons, electric motors), cuts, layers on the beat and X-rays (`examples/machines.py`).
- Pulse with music that the user brings: take the clock from its beats (`rhythm` already finds them).
- Per-scene ambience changes (crossfaded beds).
- More SFX presets authored in SFX Studio and imported through `export_reference.ts`.

## 5. Quality gates
- Done: text inside the safe area, size, contrast and collisions (`layout.py`).
- Try the workflow in Codex and Antigravity.
