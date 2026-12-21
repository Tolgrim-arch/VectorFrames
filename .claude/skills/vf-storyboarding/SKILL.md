---
name: vf-storyboarding
description: Use after the script and the art direction, to plan what is seen in every moment of a vertical video and draw it - pictures that tell something the voice does not, continuity, staging, editing rhythm, camera and transitions with a motive. Produces storyboard.md (which drives the engine) and the visual boards rendered by VectorFrames.
---

# Storyboarding

A storyboard answers one question for every moment: **what exactly is on the screen, and why does it change?** Someone who only has it must be able to draw the video without inventing anything. A list of camera moves,
emotions and effects describes nothing: "close, push-in, proud" is not a picture of anything.

## 1. See the film without sound
Before dividing it into scenes, write under `The film in pictures` what a deaf viewer would understand from start to end. If it reads "first a text about X, then an icon of Y", there is no film yet: go back to the visual idea in art.md and tell the story
with what happens to its objects.

Then receive the obligations: `Channels` in script.md says what picture, text, sound and silence promised to carry.

## 2. Divide by changes, not by sentences
A scene lasts while one picture develops. It ends when the viewer needs to see from another place, another thing or another time. Several sentences can live in one developing picture; that is usually better than a new image for each one. Long takes that transform
hold attention better than many cuts between still compositions.

## 3. Write each scene
```
### Scene 2 - permiso · "Hoy lo metes"
- Picture: The counter fills the lower third, edge to edge, lit from the left. The disc, now huge and cropped by the right side, half inside the slot.
  Behind the counter, dark, a door of light with nobody in it. The eye goes to the slot, then to the empty door.
- Happens: The disc slides in and stops. A red thread that was hidden behind it tightens towards the door, because the machine is asking for permission; the thread goes slack: nobody answers.
- Says: The object is fine, what is missing is a person at the other end. The voice only says that the server no longer exists.
- Carries: Same counter and light as scene 1; the disc is the one we saw bright, now in shadow.
- Offset: -0.3
- Transition out: match
```
Required: `Picture`, `Happens`, `Says`, and `Carries` from scene 2 on. Optional, only when they do something: `Offset`, `Shot`, `Focus`, `Camera`, `Acting`, `Text`, `Transition out`, `Sound`, `Background`, `Hold`. Their syntax is at the top of `vectorframes/storyboard.py`. Quoted
words must be said during that scene. An absent field is a decision; a filled one that means nothing is a defect.

Write the prose first. Then derive from it the camera, the text and the sound. If you catch yourself choosing a transition before knowing what is on both sides of it, stop.

## 4. Draw it
The deliverable is not the text. For each scene write its function in `video.py` with the pieces of look.py: composition and key poses (entry, development, exit), without polishing movement. This is the first pass of the final video, so nothing is thrown away.
```
python -m vectorframes check <slug>
python -m vectorframes boards <slug>     # review/boards_N.png: entry, middle and exit of each scene beside its narration
```
Open the images. In order:
- **Cover the text column.** Is the story there? Where does it get lost?
- **Look at the exit of each scene next to the entry of the following one**: does the eye land where the next thing begins? Is the change clear or does it look like a mistake?
- **Look at all the pages as one strip**: does scale vary? Is there a quiet moment? Do several frames share the same skeleton?
- **Entry, middle and exit of one scene are nearly the same**: then nothing happens in it, whatever `Happens` says.
Correct the drawings or the storyboard, and render again. Then the gate.

## Freedom the engine gives
Words place events; they do not order you to cut on them. Show it before it is said (`Offset: -0.5`), after, or during a silence. Let an image continue under the next sentence. Leave a moment without anything new. Static, when the composition speaks, is a strong choice.

References: `references/picture-and-voice.md`, `references/explaining-with-pictures.md`, `references/staging-and-camera.md`, `references/editing.md`, `references/contrasts.md`.
