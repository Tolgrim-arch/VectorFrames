# Layers, space and levels

**Layers of an important sound**: attack (what is heard first: click, crack), body (size: thud), tail (place: reverb or a long low sound). Two layers are usually enough. Separate them a few ms or by register; two sounds in the same register at the same time are one confused sound.

**Perspective.** Near: dry, bright, loud. Far: low gain, darker (lower pitch), more `reverb`. Match it to the shot: a close-up of a slot sounds dry.

**Panorama** follows the picture: `SoundDesign.pan_from_x(x)`. Moderate. On a phone much of it is lost, so nothing essential may depend on it.

**The voice.** The narration is brought to -16 LUFS before mixing, so levels mean the same with any recording. Effects are lowered while it speaks (`duck_db`, -7 dB by default). `duck=False` (in the storyboard, `(loud)`) for one or two moments. Better than ducking: place the sound in the gap between words; `words` has the times. Sharp sounds (300–3000 Hz) over consonants make words unintelligible.

**Synchrony.** `align="start"` for contacts, `"peak"` for passes, `"end"` for build-ups. Sound may come slightly after the picture (1–2 frames) and feel natural; before it, it feels wrong, except to announce something off screen.

**Phones.** Most viewers hear nothing under 200–300 Hz. Deep effects receive harmonics when they are mixed, but a moment that depends on weight needs a layer with contact too (`click`, `snap`).

**Contrast.** Think of the video as a curve: where is it emptiest, where fullest? If the density is constant, take cues away from one half.

**Measure**
```
ffmpeg -hide_banner -i mix.m4a -af ebur128=peak=true -f null -                      # about -14 LUFS; peak below -1 dBTP
ffmpeg -y -i mix.m4a -lavfi showspectrumpic=s=1600x400:legend=1 build/spectrum.png  # open it: silences appear black, hits as vertical lines
```
The critique of the final gate includes loudness, peak and list of cues.
