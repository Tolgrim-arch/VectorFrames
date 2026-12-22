# Beyond the storyboard

**Fields of `## Music`**: `Mood` (required), `Seed` (1, 2, 3...), `Transpose` (semitones, -5 to 5), `Bpm`, `Volume` (dB, 0 by default), `Ending` (`resolve` or `cut`). Notes under other names are ignored.
Without `Music:` in any scene the curve is 1, then 2 from the second scene: only a starting point.

**From code**, for something that no field covers, in sound_design.py:
```python
from vectorframes.music import Score

music = Score("tension", parts=[(0, 1), (board.T("licencia"), 0), (board.beats[4].start, 3)], seed=4, ending="cut")
design = board.sound_design(narration=voice, music=music, music_db=-2)      # music=None leaves it out
```
Tie every time to a word or a scene. `board.score()` returns the one described in the storyboard, to change something in it.

**Without a project**: `python -m vectorframes music render curious --parts 0:1,8:0,9.5:3 --duration 20 -o sample.mp3` (also .wav, .m4a).

**How it behaves.** Every part holds a whole number of beats, so its tempo bends a few percent to start exactly where you asked. It plays at about -21 LUFS alone and 9 dB lower while somebody speaks: the level the user chose by ear, so leave `Volume` at 0 unless they ask or the voice is covered. The same fields always give the same music.

**Extending it** (`vectorframes/music.py`): a mood is one row in `MOODS`: scale, progressions, instruments and patterns of 16 steps. Instruments are additive tables in `_STRUCK` and `_HELD`. When you add one, compare its loudness with the
others alone and in the mix, run `pytest tests/test_music.py`, add it to `references/moods.md`, and ask the user to listen: tests only show that it is in key, in time and at its level.
