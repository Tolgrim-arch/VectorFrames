# What makes a lyric video that one watches twice

The user sent a square video of @molo2v (January 2027: 26.2 s, 720x720, 24 fps, kittens cut out of photographs over a song) and asked for videos as dynamic as that one, with characters of `vector-irasutoya` and elastic movement, and with the same music as a test. It was measured and read frame by frame. None of its pictures, words or music is in this repository: the film `examples/lyrics.py` has words and figures of its own, and the song was mixed outside.

## How it was studied
`dissect`, and a new sheet of six frames for each strike (`--strikes`), which shows in two images what took eight by hand. Its inventory follows the order of rea-video: for each shot, what the base picture is, what is laid over it, which event of the sound it answers to. Its beats come from a new command, `song`.

## What it does, and where it is now
| Seen in the reference | In VectorFrames |
|---|---|
| A word fills the frame, its letters bent between two curves, and a silhouette covers its middle | `word(shape=)` behind `Shader([...], flat("#000"))` |
| A syllable arrives and the letters make room | `word([(1.2, "HIE"), (1.5, "LO")])` |
| It arrives 40 % too large or as a thin sheet, and settles in 5 to 8 frames | `by="over"`, `"slab"`, `"burst"` |
| The next word turns over the colours of the one before | `Blend(..., "difference")` |
| Letters and outlines redrawn 7 or 8 times a second | `rough=`, `boil=` |
| Syllables in yellow, the sung ones in white | `lit=` |
| Day, dusk and night on three beats, and the figures do not move | `hours` |
| A drawn frame of two flat colours before the jump | `flash` |
| Half natural, half poster, and a pan that leaves the person behind | `split`, `backdrop("torn")` |
| A slow push in every shot and a kick on the beat | `handheld` |
| Scribbles around who floats, a column of light | `doodles`, `backdrop("beam")` |

## What it measures
`dissect film.mp4 --against reference.mp4`, both with the same song:

| | Reference | `examples/lyrics.py` |
|---|---|---|
| Length | 26.2 s | 26.2 s |
| Frames that move, and a lot | 64 %, 30 % | 100 %, 51 % |
| Longest rest | 0.77 s | none |
| A strike every | 0.97 s (27) | 0.85 s (31) |
| Of them, clean cuts | 18 | 17 |
| Loudness, range, peak | -14.0 LUFS, 0.8 LU, -4.2 dBTP | -14.0 LUFS, 0.9 LU, -4.0 dBTP |

"Strikes that are heard" says 4 % and 3 %, less than by chance in both: a song this dense hides every attack from that measure, so do not read it here. Where the beats are comes from `song`.

## What was learnt
- Its energy is in the **change of language**, not in the movement: 64 % of its frames move, less than in our films. Each phrase has another world, and each world lasts 1.2 to 3.2 s.
- The word is the scenery. Ten of its fifteen shots would be empty without it.
- A figure that is only an outline can be covered and cover: that is why word and person fit in one frame.
- Our version moves in every frame because its people breathe; the reference rests on purpose after each blow. Both work: rest with `sway=0` and no `handheld` when a joke needs it.
- One page with the whole film asked for 12 GB: `render --parts` paints each scene alone and repeats only what has changed.
