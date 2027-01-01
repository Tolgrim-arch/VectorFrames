# What makes a video that never rests

The user sent a vertical video of @paidbyfacu (January 2027: 79.0 s, 720x1280, 30 fps, narrated in Spanish, about motion design with AI) and asked that VectorFrames could make videos as dynamic as that one, with its sound. It was measured and read frame by frame, not copied: none of its pictures, sounds, words or characters is in this repository.

## How it was studied
`python -m vectorframes dissect`, rewritten for this, and its sheets at 6 and 30 frames a second. The first version of `dissect` listed shots and found one of 13.5 s in the busiest part of the video: where the camera whips, no frame is a cut. So now it measures *strikes* (bursts of change, at most one each 0.25 s) and *rests*.

## What it measures
| | Reference | `examples/kinetic.py` |
|---|---|---|
| Frames that move | 98 % | 98 % |
| Frames with a lot of movement | 53 % | 41 % |
| Longest rest | 0.27 s | 0.13 s |
| A strike every | 0.86 s (92) | 0.78 s (37) |
| Of them, clean cuts | 13 | 6 |
| Strikes that are heard (by chance) | 65 % (53) | 76 % (36) |
| Loudness, range | -14.1 LUFS, 1.1 LU | -14.0 LUFS, 1.6 LU |
| True peak | -0.9 dBTP | -1.7 dBTP |
| Width of the sound | -14.0 dB | -19.0 dB |

Heard by chance is the share of any instants in which an effect swells: the larger the difference with it, the tighter the sound. Its effects are wide (side 14 dB under the centre), its voice is mono and alone in the centre.

## What it does, and where it is now
| Seen in the reference | In VectorFrames |
|---|---|
| Trails on everything that moves fast, in visible steps | `Composition(shutter=)`, which sums up to 12 instants of the scene and leaves captions sharp |
| Scenes that whip into the next one, with matched direction and speed | `join(..., "whip:left")`, cut in its fastest frame |
| One word repeated in rows that stretch | `type_wall` |
| Letters that arrive in an arc; inflated 3D letters | `letters(by="arc")`, `balloon` |
| Halftone, sun rays, grids, never a flat background | `backdrop`, `Halftone` |
| Counters that roll and burst | `odometer`, with `confetti` or `sparks` |
| Mosaics of shapes that change on the beat | `mosaic` |
| The camera jumps to what is said; the colour flips | `punch_in`, `flip` |
| Diagonal wipe with bars, circle that opens | `join(..., "wipe")`, `"flood"` |
| Small captions, the words to come dimmed | captions `kinetic` (`CaptionStyle.ahead`) |
| A mascot in every place | `ShapeGuy`, `Actor` |
| Each movement with its sound | `Hit` in each piece and `kinetic_sound.score` |

Not built: photographed paper collage and products rendered in 3D. They need real pictures (`Picture`) or models, and no code draws them well.

## What was learnt
- **Cutting more does not do it**: 13 clean cuts of 92 strikes. The rest happens inside the scenes or is the passage between two.
- Our first film moved as much (98 % of the frames) and struck every 1.26 s. It lacked no piece: each scene had one strike, its entrance. `punch_in` and `flip` are that second strike.
- **The times of the sounds are not written**: they come from the piece that moves, so a change in the picture changes the mix.
- A trail of few copies looks better than a perfect blur, and each copy is a whole painting: cost goes with speed.

## What was read
rea-video (the idea of an inventory with effects tied to events), LottieFiles motion-design-skill, CloudAI-X threejs-skills, GSAP skills, HyperFrames skills, Remotion skills and impeccable, which the video shows. They were read, not run, and no code was copied; licences in `docs/CREDITS.md`. They agree on what `join` and `letters` do: cut on movement, arrive for longer than you leave, stagger, and no transition without a cause. Remotion and Three.js were not added: a second engine would double what an agent must learn.
