# Music

VectorFrames composes original music in code: no samples, licences or claims, the same result every time. It is modest: accompaniment that follows the story, not a song. `python -m vectorframes music list` shows the moods
(tension, curious, wonder, drive, arcade, melancholy, playful), and `music render <mood> -o build/sample.wav` writes a sample.

```python
from vectorframes.music import Score

turn, payoff = board.T("licencia"), board.beats[4].start
music = Score("tension", parts=[(0, 1), (board.beats[1].start, 2), (turn, 0), (payoff, 3)], seed=4)
design = board.sound_design(narration=voice, music=music)
```

**Intensity of each part**: 0 silence, 1 harmony and bass, 2 adds the pulse, 3 adds melody and full rhythm. Each part starts exactly at its time, so tie the times to words and scenes, never to typed seconds. The tempo bends a little to
fit; a part shorter than two seconds has no room for an idea, except silence.

**Write the curve from the story**
- What does the viewer feel in each part? The music may confirm it, or contradict it (a playful tune under an absurd policy). Contradiction is irony: use it on purpose.
- It should not start at 3. If everything is intense from the start, nothing rises.
- **The stop is the strongest thing it can do.** Cut to 0 on the hardest fact, half a second to two seconds, and come back changed.
- Two or three changes in forty seconds are enough. A change with no change in the story is noise.
- The ending: `"resolve"` closes with a chord that rings; `"cut"` ends dry, for an ending that stays open, or for a loop.

**Choosing.** Mood from the feeling, not the topic: a video about games does not need `arcade`. `transpose` (-3 to 3) and `bpm` (±10 %) give colour; `seed` changes the melody. Do not repeat mood and seed from the previous video.

**With the voice.** The music plays 9 dB lower while somebody speaks and returns in the gaps. `music_db=-3` for dense narration. Keep 3 for stretches with little voice: its melody competes with words. With music, `Ambience` is seldom needed.

**Without music.** A single bare voice can be right for something serious. Then the silence and three well-chosen sounds carry it, and you say why.

**What you can check**: that its changes coincide with the story (`critique` prints the parts), loudness, and a spectrogram. Not whether it is moving. Say so.
