---
name: vf-composing
description: Use when a video's music must be excellent, a song is written or changed, it must sound like a big band (Cuphead), a game battle (Undertale) or 8 bits, or the music engine grows.
---

# Composing music that is worth hearing

The user approved this sound by ear ("much better, a big change"). This is how it is made, so that the next one is as good or better.
Which mood a voiced video needs, and where it rises, is `vf-music`. The clock and the sounds of the action are `vf-pulse`.

## Two places, the same instruments
| Video | Where the music is written | Hear and measure |
|---|---|---|
| pixelbeat (no voice) | `Song(ck, style, sections, root=)` in video.py | `python -m vectorframes mix <slug>` |
| with a voice | `## Music` in storyboard.md, or `<slug>/song.md` (`music new <slug> --like <mood>`) | `python -m vectorframes music analyze <slug>` |

Instruments are synthesized in `vectorframes/studio.py`: pad, strings, epiano, marimba, bell, pluck, bass, bass_pluck, chip, chip_soft, whistle, piano, brass, steel (drums of the Caribbean), super (a wide, bright saw), and the keyboards below; real drums, riser, crash.

## Keyboards: a piano or an electronic keyboard
`grand` (concert piano), `felt` (soft and near), `piano` (bright, pop), `epiano` (electric, warm), `synth_keys` (electronic keyboard of the eighties), `organ`, `clav` (funk). All work as any other instrument: `stab_voice=` and `voices=` of a pulse Style, `Melody instrument:` of song.md.
To play notes alone (a tune at a piano, a chord under a title, a key for each letter):
```bash
python -m vectorframes music play                    # the keyboards and how notes are written
python -m vectorframes music play "Do4:2 Mi4:2 Sol4+Do5:4 Am:8 ; C2:16" --instrument grand --bpm 90 --pedal -o keys.mp3
```
In Python, `keyboard.play(text, "felt", bpm=, pedal=, strength=)` returns the samples. In a film, the file goes in `kinetic_sound.score(files={"keys": "keys.wav"})` with `Hit(2.0, "keys")`.
Do not use the pedal through a change of chord: two chords would sound at once. Under 200 Hz a phone plays little, so the tune goes from C4 up.

## A big band of the thirties: swing, ragtime, noir (the sound of Cuphead and of old cartoons)
```bash
python -m vectorframes music band                                     # the feels and what each is for
python -m vectorframes music band swing --seed 3 --key D -o tune.mp3  # a whole original tune, and tune.py with every chord, player and note
python -m vectorframes music band tune.py -o tune.mp3                 # again, after your changes
```
Options: `--bpm`, `--bars` (12 or more), `--loop`, `--old 0..1` (from a clean studio to a worn record). Try three or four seeds, then **write the tune by hand** in tune.py: the written ones are better. `examples/bigband.py` has a fight and a rag written so.
- `Band(clock, chords, parts, tunes=, feel=)` in `vectorframes/bigband.py`. Each part says who plays: `drums brushes toms bass piano`, and the winds as `role:who`: a tune (`A:trumpets`), `answer:saxes`, `hits:brass`, `pad:saxes`, `solo:clarinet`. Who: trumpets, trombones, saxes, brass, tutti, or one: trumpet, plunger (wa-wa), trombone, sax, clarinet, xylophone, ragtime.
- It walks the bass, swings by its tempo, harmonizes the sections, plays falls, shakes and growls, and improvises by itself. You write chords and tune, in straight eighths (`:2`).
- What makes it sound of then: an idea of two bars that comes back; a section asks and another answers; minor sixths (`Dm6`) for a fight, chains of sevenths (`C A7 D7 G7`) for a rag; a solo after the bridge; everybody at the end; `breaks=` where the band stops and one goes on.
- One thing in front at a time: a tune, or a solo, with `hits` or `pad` behind. Two tunes together blur.
- **Where it goes.** With a voice: `music set <slug> swing` (or any feel, `--theme "..."` for your tune), and the intensities of the storyboard do the rest: 1 harmony, 2 rhythm, 3 the tune. On the beat: `song = compose("chip", bars=16, loop=True); ck = song.clock`, then `Pulse(ck, song)` (`volume=0.6` if the hits are buried). In a film: `song = Band(...)`, then `song --over film.py`.
- **Write original tunes.** The style of an era is free; the melodies of a game are not: never transcribe them, and do not name a tune as if it were of the game.

## The battles of a game: 8 bits, guitars and a tune that comes back (the sound of Undertale)
The same command and the same `Band`, with two feels more: `chip` (a first meeting, a comic enemy) and `battle` (a boss, the last fight).
```bash
python -m vectorframes music band battle --seed 2 -o boss.mp3
python -m vectorframes music band chip   --theme "A4:2 D5:2 E5:2 F5:4 E5:2 C5:4 | D5:6 A4:2 -:8" -o meeting.mp3    # your tune (2, 4 or 8 bars); the chords are found
python -m vectorframes music band battle --theme "(the same)" -o boss.mp3                                           # a leitmotif: also in noir, swing or ragtime
python -m vectorframes music band examples/battle.py:last -o last.mp3                                                # one tune of a file that has several
```
- **The leitmotif is the style**, more than the instruments: one tune per character, and in each scene other players, tempo and harmony. `examples/battle.py` tells a story with one tune: `meeting`, `song` (the fight) and `last`.
- Players more: `guitar` (the chords; as `A:guitar`, the solo), `arp`, `half` (drums at half speed), and `strings`, `chips`, `chip_lead`, `grand`, `synth_keys`, `bell`. `A+2:guitar` plays the tune two semitones higher; give that part its chords two higher too.
- `A:strings A:chip_lead A:guitar` is one tune, thicker: first alone, then with two, at the end with three.
- Shape: riff, tune alone, tune thicker, bridge at half speed (the pity, the doubt), the tune higher. A last fight may begin with the piano alone.
- Write your own theme. Four repeated notes and a leap up are somebody else's very famous one: stay away from it.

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
