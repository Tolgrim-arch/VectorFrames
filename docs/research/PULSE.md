# What makes the dithered, synchronised shorts satisfying

The user gave six vertical videos (December 2026) and asked for the tools to make videos like them. Four show machines (a drill, a hair clipper, a radial engine, an electric toothbrush; account @engineeredwithin1) and two the body
(a cracking knuckle, a liver; account @science_in_8bit). They were measured, not copied: none of their pictures or sounds is in this repository. All six: 720x1280, 30 fps, no voice.

## How it was studied
1. [rea-video](https://github.com/JuneYaooo/rea-video) 0.1.0, run outside this repository because the user asked for it. It gave the cuts, the texts on screen and a tempo, which is a good inventory.
   It did not explain these videos: without a vision model nearly every shot had a confidence under 0.6, it said "beat-synced: false" in all six, called one of them AI video and heard a voice where there is none.
2. A meter of our own for what it could not see: `python -m vectorframes rhythm <video>` (`vectorframes/rhythm.py`). It finds the hits of the sound, the grid that explains them, the jumps of the picture and the seam of the loop.
3. Frame by frame reading of the pictures: size of the pixel, colours, outlines, signs, what moves in each beat.

## Synchrony, measured
| Video | Tempo | Length | Sounds on a sixteenth (within 25 ms) | Typical error | Sound and picture together (by chance) |
|---|---|---|---|---|---|
| Drill | 120 | 56 beats, 28 s | 85 % of 144 | 1.8 ms | 51 % (46) |
| Clipper | 112.5 | 64 beats, 34.13 s | 90 % of 152 | 1.8 ms | 78 % (42) |
| Radial engine | 128.57 | 60 beats, 28 s | 99 % of 118 | 1.9 ms | 47 % (42) |
| Toothbrush | 120 | 64 beats, 32 s | 98 % of 135 | 1.8 ms | 44 % (41) |
| Knuckle | 120 | 64 beats, 32 s | 74 % of 208 | 7.0 ms | 96 % (55) |
| Liver | 120 | 64 beats, 32 s | 86 % of 167 | 2.0 ms | 82 % (49) |

"Together" counts jumps of the whole picture. In three machines it is near chance, because they turn without stopping: there the tie is that each turn is a beat, which this figure does not see.
- **The length is a whole number of beats** in all six, and the last frame leads into the first.
- **Tempo and slow motion are one decision.** 7,200 strokes a minute, 64 times slower, are 112.5 a minute: the odd tempo is the machine. Going from 64 to 32 and 16 times slower doubles the hits and raises them an octave each time.
- 4 to 6 sounds a second, each of a recognisable material. Small things tick, weights thump, rewards go up in pitch.
- Something new happens every beat, a new part or camera every 4 to 8, and the music opens and takes away with it.

## Sound, measured
Energy by band against the total (dB), in the drill and the clipper: under 60 Hz -10 and -12; 60 to 150 Hz -2; 150 to 400 Hz -7; 400 Hz to 1 kHz -10; 1 to 3 kHz -14; 3 to 7 kHz -20; over 7 kHz -27. Peaks 13 to 15 dB over the average: the hits breathe.

## Picture
- A canvas of about 360x640, enlarged. Outlines of one pixel, in a deep tone.
- 3 to 6 tones per material. The Bayer pattern is only the step between two of them; faces of one tone stay clean. A dither over the whole picture is noise.
- The thing fills the frame and never stops. Backgrounds are quiet, of one or two tones.
- Little writing: a question, names of the parts with a line, a counter, one large shout every eight beats.

## What VectorFrames got from this
| Need | Piece |
|---|---|
| One clock for picture and sound | `pulse.Clock`, `tempo_for`, `Spin` |
| Solid machines and soft bodies in big pixels | `pulse.solid`, `pulse.canvas`, `pulse.letters`, `pulse.hud` |
| Sounds with a material, in key; a song in bars | `pulse.synth`, `pulse.song` |
| Events that are heard and move the picture from one list | `Pulse.on` |
| To check it without ears | `rhythm`, `check <slug>` |
| The look over any other video | `dither`, `render --dither` |
| The method, for any agent | skill `vf-pulse`, style `styles/dithering` |

The first video made with them, `projects/disco-duro`, prints the same figures after its render (`python -m vectorframes rhythm`).

## Limits
These six were chosen by the user as satisfying; there are no figures of retention behind them, and six is not a sample. That synchrony causes the pleasure is an explanation, not something measured here.
