---
name: vf-sound-design
description: Use to design and mix the sound of a VectorFrames video - what the video sounds like, where it thins out, which events deserve a sound, recurring sonic motifs, layers, perspective, ducking under the voice, loudness - and to verify the mix without being able to listen. Produces sound_design.py and mix.m4a.
---

# Sound design

Sound says what the picture cannot: weight, material, distance, danger, relief. In a narrated short the voice is the lead. Every other sound enters because something is worth hearing, and the rest stays out, which also sounds.

## Design before placing
1. **What is this world made of?** Paper, glass, server fans, coins. Choose three to five materials from the story and stay with them. That is the video's acoustic identity.
2. **What is the motif?** One sound tied to the visual motif, that changes with it: the thread that tightens has a pitch; when it is cut, the pitch is missing.
3. **Where does it thin out?** Decide it first. Before the turn or after the hardest sentence, lower everything but never to nothing: the music keeps going. A hit is heard as big if there was little before it.
4. **Which events deserve sound?** Go through `Happens`. Usually those with contact, change of state or consequence. A cut is not an event. Something appearing is not an event either, unless it arrives from somewhere.
5. Write next to each cue, in the code, why it exists. If the reason is "so that it's not empty", delete it.

6. **What is the music doing there?** It never stops (the user's rule), and you open `build/music.png` after every mix. It is already decided in the storyboard (`vf-music`) and `board.sound_design` places it. In its quiet parts: an effect inside one needs almost no volume.

## Not by default
Whoosh on a cut, pop on an appearance, riser before a revelation, sparkle on something good, rising scale on lists, ambience or the same music under everything. They are the sounds of a template. The storyboard no longer adds any on its own. The user likes sound that rewards and pulls you in, so do use
impact and progressions, where the story has a reward or a build-up.

## Write it
Simple cues go in the storyboard (`Sound: thud on "cierra" (peak)`). Layers, movement and ambience in `sound_design.py`:
```python
design = board.sound_design(narration=voice, ambience=Ambience(root_hz=48, level=0.03, brightness=0.15))
t = board.beats[1].start + 0.9                    # the disc reaches the end of the slot
design.add(t, "thud", gain=0.5, pan=SoundDesign.pan_from_x(760))      # weight: contact with the machine
design.add(t + 0.03, "click", gain=0.25, pitch=-5, reverb=0.1)        # material: old plastic
```
`gain` means the same for every effect: 1 is as strong as a stressed syllable. Start at 0.2 to 0.5, and keep 0.7 or more for the one or two moments that must hit.

`references/palette.md` says what each preset is useful for and how to transform it. `references/mix.md` covers layers, perspective, voice and levels.

Then `python -m vectorframes mix <slug>`, which writes mix.m4a at -14 LUFS.

## Verify, and be honest about it
You can **measure**: loudness, peak, number of cues, their time against the picture, spectrogram. You can **reason** about whether a sound corresponds to what is seen. If you cannot hear, you have not listened: never write that the mix "sounds good". Say what was measured, and that nobody has
listened to it.
- Every cue is within one or two frames of its event (compare with `preview --from --to`).
- Names repeat? Three `whoosh` in thirty seconds is already a habit.
- Is there a stretch of at least one second with only voice, and another with nothing?
- With music: do its changes fall on changes of the story, and does it stop at least once?
