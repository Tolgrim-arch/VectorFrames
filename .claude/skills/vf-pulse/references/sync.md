# Tempo, slow motion, song and sounds

## The clock
`Clock(bpm, bars)` refuses a length that is not a whole number of frames and tells you the nearest tempo that is. `ck.at(beat)` gives seconds, `ck.to_beat(t)` beats, `ck.every(0.5, 8, 12)` a list of beats.
Other tools of VectorFrames that ask for seconds take `[ck.at(b) for b in beats]`.

## Slow motion that stays on the beat
Six references measured, one trick in the four of machines: the speed on screen is the real one divided by a power of two, and the tempo comes from it. A clipper of 7,200 strokes a minute, 64 times slower, gives 112.5 a minute: a stroke per beat.
Half of that slowness is a stroke every half beat, one octave higher. The ear understands "faster" before the eye.
```python
bpm, k = tempo_for(7200)                      # 112.5 and 6 (2**6 = 64 times slower). hits_per_turn=3 for a thing with three blades
spin = Spin(ck, 7200, [(0, 1), (8, 64), (48, 32), (49, 16), (50, 8)], glide=[0, 3, 0, 0, 0])
disc.turn("z", -spin.angle(t))                # what is seen
v.on("turn", [t for t in spin.hits() if 6 < t < 14], "thump", seconds=True)      # what is heard: the same turns
v.motor(spin)                                 # over 16 hits a second they join in one note, which this plays
v.motor(spin, rasp=0.7, gain=lambda t: ...)   # a dirty exhaust or a saw in wood; gain may change with the seconds
```
`glide` is how many beats a change takes. After it the phase is corrected so that the turn falls on the beat again. End in the speed of the start or the loop will jump (`spin.loops`).
The figure on screen is real: `spin.shown_rpm(t)` for the counter, `spin.divider(t)` for "64× MÁS LENTO".

## The song
`Song(ck, style, sections, root=, stops=, builds=, sweep=)`. Styles: `engine` (machines), `arcade` (games, repositories, lists), `curious` (body, nature), `tension` (disputes, countdowns).
- `sections`: from which bar, which instruments: `[(0, "kick hat bass"), (4, "bass pad"), (12, "all")]`. Instruments: kick, snare, hat, shaker, bass, arp, pad, lead, bell, stab (chords in rhythm), answer (a second tune). Take away before you add: a part with only `pad bass` makes the next one large.
- `root`: the hits per second of the machine (7,200 rpm is 120 Hz: `root=60`), and song and machine are in tune.
- The song plays with the instruments of `studio.py`, each style its own. A part that adds instruments gets a riser of one bar and a crash by itself; phrases of four bars answer and walk into the next chord.
- **To make it dance and to tell a story with it**: `builds=[(12, 4)]` a roll of claps that ends on beat 16; `sweep=[(0, 450), (16, 18000)]` the whole band behind a wall that opens; a third item in a section changes the style of that part. All of it, with an example, in `vf-composing`.
- No silences (the user's rule): where `pad` is not asked for, a quiet one holds. `stops=[(beat, beats)]` is a breath before a big hit: drums and melody hold back, the pad stays. After `mix` or `render`, open `build/music.png`: no black columns.
- No style fits: give `Song` your own, `dataclasses.replace(STYLES["engine"], chords=(0, 5, 3, 4), lead=((0, 7, 1), (2, 9, 1)))` (from `vectorframes.pulse.song`); measure the render with `python -m vectorframes music analyze video.mp4`.
- `lead` competes with the sounds of the action: keep it for the end.

## The sounds of the action
| Family | Sounds | For |
|---|---|---|
| small | `tick` `pop` `blip` `bubble` | teeth, letters, bits, tags, cells |
| hard | `clack` `snip` `clank` | latches, keys, relays, blades, metal that rings |
| weight | `thump` `boom` `kick` `bang` | a turn, something that lands, a new part, an engine that fires |
| matter | `chop` `splash` | wood that gives way, something that falls into water |
| a drink | `crack` `fizz` `pour` `ice` `gulp` | a can that opens, its gas, a stream that fills a glass (give it `length=`), a cube against the glass, a swallow |
| energy | `zap` `servo` `scratch` `whoosh` `swell` | current, small motors, friction, a camera, the wait before a hit |
| meaning | `coin` `bell` `pluck` `wrong` | a reward, an answer, a note of a melody, a no |

`whoosh` and `swell` are placed so that they END on the event. Everything else starts on it.
Level: 0.3 to 0.5 for what happens many times a second, 0.8 to 1 for one per beat. If two sounds share an instant, one of them is low and the other high.

## A sound that is missing
`synth.EVENTS` are functions `f(hz, seconds, random) -> samples` of ten lines. Add yours to `vectorframes/pulse/synth.py` with a docstring that says what makes that noise. A continuous sound (wind, a motor) is a function with `@v.sound` that receives the track.

## What was measured in the references
`docs/research/PULSE.md`. Useful as a ruler for your own render (`rhythm` prints the same figures): 85 to 99 % of the sounds within 25 ms of a sixteenth in the machines, 74 to 86 % in the ones of the body; 4 to 6 sounds a second.
Tone: their energy is at 60 to 400 Hz, falls about 9 dB towards 3 kHz and keeps peaks 13 to 15 dB over its average: hits are not flattened. `mix` already aims at that.
