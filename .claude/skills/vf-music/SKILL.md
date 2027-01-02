---
name: vf-music
description: Use whenever a video needs music, or it must be added, changed, lowered or removed. Choosing a mood, where the music rises, falls and stops with the story, and checking it. Original and offline.
---

# Music

VectorFrames composes its own accompaniment. Do not look for tracks, samples or services. You decide the mood and the curve; the tool writes harmony, bass, pulse and melody, lands every change on the exact word, and lowers
the music under the voice.

## The whole procedure
```bash
python -m vectorframes music list                          # the moods and what each is for
python -m vectorframes music set <slug> tension --seed 4   # writes "## Music" in storyboard.md (run it again to change it)
python -m vectorframes music check <slug>                  # the curve beside scenes and words, and what to look at again
```
Between `set` and `check`, write the curve in the scenes that change it:
```
- Music: 2                              from the start of this scene
- Music: 1 on "licencia"; 3 on "Por eso"    at those words
```
1 harmony and bass, 2 adds the pulse, 3 adds melody and full rhythm. A value stays until the next one. That is all: `python -m vectorframes mix <slug>` puts it under the voice once
there is a recording. `set`, `check` and `preview` work before that, with estimated times, and the changes move to the real words when the recording arrives. Music fields do not reopen the storyboard review: change them freely.

## When no mood fits: write the song
```bash
python -m vectorframes music new <slug> --like tension     # <slug>/song.md: the mood written out, and `Mood: song` in the storyboard
```
Change in it the key, the tempo, one chord per bar, the melody note by note (`E5:4 -:2 G5:2 A5:8 | ...`, sixteenths, each bar adds 16), the bass and arpeggio patterns, the drums and three instruments. A line you delete comes from the mood;
a mistake says what to write instead. The curve of intensities works as with any mood: the written melody is heard at 3.
Write a song when the video has its own world (a game, a country, a decade), when a series needs one theme, or when the user asks for something that the seven do not give. Keep the chords simple and repeat the tune: a viewer remembers
four bars, not sixteen.

**A band instead of a mood**, chosen in the same way: `music set <slug> swing|ragtime|noir|chip|battle` (the thirties of Cuphead; 8 bits and the battles of Undertale). `--theme "A4:2 D5:2 E5:4 ..."` makes it play your tune: the same one in every video of a series is its signature. `music battle -o sample.mp3` to hear one.

For a tune of real quality, a better sound than the last one, pianos and the band in detail, read `vf-composing`.

## The music never stops
The user's rule: no silences, in any video. Lower it to 1 where something has to be heard alone; never cut it. A 0 in the storyboard plays as 1 (only `Silence: yes` under `## Music`, when the user asks for one, brings it back).

## You cannot listen: measure and look, always
`mix` (and `render` of a video without a voice) prints the figures and writes `build/music.png`. **Open that picture after every mix.** A black column is a silence: fix it. Do not deliver without having looked.
```bash
python -m vectorframes music analyze <slug>                # figures, what is wrong, and build/music.png (spectrum, written notes, level): open it
python -m vectorframes music analyze file.mp3              # any audio, also the user's reference
python -m vectorframes music audition <slug> --seeds 4     # the same song with other melodies, each measured, as files
```
Fix every line it points out (notes a semitone apart, much of it under what a phone plays, cancelling in mono, flat peaks, no change from start to end). In the picture check that each change of intensity is where the story turns, that no column is black
and that the melody stands apart from the arpeggio. A clean report means no measurable fault, not a good tune: when it matters, send the user two or three auditions.

## Decide it from the story
1. **What should be felt that is not said?** Choose the mood from that, not from the topic: a video about games does not need `arcade`. The music may agree with the story or contradict it (a playful tune under an absurd policy is irony).
2. **Where does the story change?** Read `Progression` in story.md. Two or three changes in forty seconds, each on the word that causes it. A change of music with no change in the story is noise.
3. **Where does it breathe?** Drop to 1 on the hardest fact and come back stronger. The drop is heard as much as a cut, and the music never stops.
4. **Where is the 3?** In the payoff, or where there is little voice: its melody competes with words. If it starts at 3, it can only go down.
5. **How does it end?** `Ending: resolve` closes with a chord that rings. `Ending: cut` (`--ending cut`) stops dry: for an open question, or a video that loops.

Usually a video that should grip has music. A bare voice can be stronger for something grave: then write `none: <why>`.

## Weak and strong
Weak: `Mood: drive`, 2 from start to end. A carpet: after five seconds nobody hears it, and nothing in the story is bigger than anything else.
Strong: `Mood: tension`. 1 while the player tells it calmly; 2 on "avisó a Microsoft"; 1 on "se la cerró a él"; two seconds where the voice stands out; 2 with the explanation; 3 on the call to act.

## If something is not right
| | Do |
|---|---|
| It covers the voice | `music set <slug> <mood> --volume -3` (or `Volume: -3` under `## Music`); 2 instead of 3 |
| It is hardly noticed | `--volume 3`; more contrast between parts before more volume |
| The melody does not suit | `music audition`, or another `Seed`, or write it (`music new`) |
| Too dark or too bright | `Transpose: 2` or `-2`, or another mood |
| Too slow or too fast | `Bpm:` within 10 % of the mood's |
| The user wants to hear it now | `music preview <slug>` writes build/music_preview.mp3, with the voice if there is one |
| The user asks to remove it | `music set <slug> "none: the user prefers it without music"` |

You cannot listen. You can say where it changes, its loudness and what you intended; never that it sounds good. If the user says what they feel is wrong, translate it with this table.

Then `vf-sound-design`: effects are chosen knowing the music, and never ask it for silence.
