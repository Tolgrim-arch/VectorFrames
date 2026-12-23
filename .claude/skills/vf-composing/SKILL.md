---
name: vf-composing
description: Use when the music of a VectorFrames video has to be excellent, when a song is written or changed (a pixelbeat Song, a custom Style, song.md), when the user asks for better music or a new sound, or when the music engine grows. How to compose it, measure it and prove it is better than the last one.
---

# Composing music that is worth hearing

The user approved this sound by ear ("much better, a big change"). This is how it is made, so that the next one is as good or better.
Which mood a voiced video needs, and where it rises, is `vf-music`. The clock and the sounds of the action are `vf-pulse`.

## Two places, the same instruments
| Video | Where the music is written | Hear and measure |
|---|---|---|
| pixelbeat (no voice) | `Song(ck, style, sections, root=)` in video.py | `python -m vectorframes mix <slug>` |
| with a voice | `## Music` in storyboard.md, or `<slug>/song.md` (`music new <slug> --like <mood>`) | `python -m vectorframes music analyze <slug>` |

Instruments are synthesized in `vectorframes/studio.py`: pad, strings, epiano, marimba, bell, pluck, bass, bass_pluck, chip, chip_soft, whistle, piano, brass, steel (drums of the Caribbean), super (a wide, bright saw); real drums, riser, crash.

## What makes it good
1. **Harmony that moves little and never stops.** Four bars, one chord each, voices going to the nearest note; sevenths for warmth. The pad is the floor: the sound never goes silent (the user's rule).
2. **One tune that can be hummed.** A short idea, its answer, the idea again, a landing on the root. Leave rests: two or three notes per beat at most, and the last note of the phrase long.
3. **Each register has one owner.** Bass under 200 Hz, pad 150 to 800, arpeggio 500 to 2000, melody and bell above. The hits of the action live at 900 to 3000: the music keeps back there.
4. **A groove that breathes.** Kick and bass agree; hats uneven in strength; ghost notes; a fill before a new part; the bass walks into the next phrase.
5. **A shape in blocks of 2 or 4 bars.** Start thin, add one thing at a time, then take away (`pad bass`) just before the biggest hit, and give everything after it. A part that adds instruments gets riser and crash by itself.
6. **It belongs to the video.** Tempo from the machine or the topic, `root` from its hits per second, and `song.hz(beat, step)` for the pitched sounds of the action.
7. **It works on a phone.** A phone plays little under 200 Hz: a bass needs upper harmonics (`bass_pluck`), and the tune must be above 400 Hz.

## A song of its own (pixelbeat)
The four styles are starting points. A video with its own world gets its own chords, tune and voices:
```python
import dataclasses
from vectorframes.pulse.song import STYLES

mine = dataclasses.replace(STYLES["arcade"], chords=(0, 3, 4, 0), seventh=True,
                           voices=("chip_soft", "bass_pluck", "pluck", "chip", "bell"),            # pad, bass, arp, lead, bell
                           lead=((0, 7, 1), (1.5, 9, 0.5), (2, 11, 2), (4, 9, 1), (5.5, 8, 0.5), (6, 7, 2)))  # beat in 2 bars, scale step, beats
song = Song(ck, mine, [(0, "pad hat"), (2, "pad arp hat"), (4, "kick snare hat bass arp"), (8, "pad bass"), (10, "all")], root=60)   # 16 bars
```
**A real pop song** (commercials, parties, games) needs four things more. The whole of it is in `projects/fizzpop/video.py`:
```python
pop = dataclasses.replace(STYLES["arcade"], chords=(3, 4, 2, 5), stab="x..x..x...x..x..", stab_voice="piano",      # the chords in syncopation: what makes one dance
                          lead=TUNE, phrase=4, tune="key", answer=REPLY, answer_voice="marimba")               # a melody of 4 bars, in degrees of the key; REPLY sings in its rests
song = Song(ck, pop, [(0, "pad arp kick"), (4, "all"), (6, "kick snare pad bell", {"kick": "x...............", "snare": "........x.......", "clap": False}), (8, "all", {"lead_double": "super"})],   # half time, then the tune doubled
            builds=[(12, 4)], sweep=[(0, 450), (12, 700), (16, 18000)], root=78)                              # a roll, and the filter that opens with the picture
```
Tie `sweep` to the story: closed while something is shut, hot or far away, open when it is freed.

Also in a Style: `mode`, `kick`, `snare`, `hat`, `bass` (16 sixteenths), `arp`, `swing`, `clap`. For a voiced video the same choices are lines of `song.md`.

## Measure, then look, every time
`mix` and `render` print figures, the balance of music against action, and write `build/music.png`. **Open the picture.**
| Check | Good | If not |
|---|---|---|
| black columns, "silence from" | none | add `pad`; do not leave a section with only drums |
| "music over the action" at 900-3000 Hz | at most 6 dB | fewer `bell`/`lead` there, `Song(volume=0.8)`, or lower-pitched arp |
| "on a phone speaker it loses", in the finished mix | under 6 dB (music alone reads 1 or 2 more) | brighter bass, more melody and pad, less sub |
| "variety" and the picture | the parts look different | add and remove instruments between parts |
| "notes a semitone apart" (song.md) | none | change the melody note to one of the chord |

The meter finds faults; it does not know if the tune is good. Never say that it sounds good: you cannot hear it.

## To make it better than the last one
1. Render what exists, keep the file. Change one thing. Render again and run `python -m vectorframes music analyze <file>` on both.
2. Give the user **the same video before and after**, and two or three candidates when the taste is in doubt (`music audition <slug> --seeds 3` for voiced videos). Their ear decides; write what they liked in the table of taste below.
3. A sound that is missing is a function and a row in `VOICES` (or `DRUMS`) of `studio.py`; a new style of song is a row in `STYLES` of `pulse/song.py`. Then measure every style, `pytest tests/test_pulse.py tests/test_music.py`, and commit.

Ideas not yet built: side-chain on the arpeggio, a change of key for the last chorus, a tape stop on the last bar, styles for culture and history topics.

## Taste of this user
- Likes: continuous chords, rises before each new part, presence on the phone, every action in time with the music.
- Does not want: silences in the music.
