---
name: vf-video-build
description: Use to implement an approved storyboard as a VectorFrames composition (video.py) - elements, animation helpers, word-synced timing, captions, camera, previews, HyperFrames lint and render.
---

# Building the video (VectorFrames API)

Reference implementation: `examples/pixelai/spot.py`. Run `python -m vectorframes --help` for commands.

## Start from the storyboard
`Storyboard` already does cuts, camera, transitions, acting, on-screen text and sound cues. You only draw what is in
each scene; don't re-code timing by hand.
```python
board = Storyboard.load(HERE / "storyboard.md", words)

@board.scene("storm")                       # scene name from storyboard.md
def storm(s):                               # s.duration, s.T("word") -> local time
    hero = s.perform(Actor("hero", body=[...], face_y=-0.5))   # plays this scene's Acting cues
    hero.move(s.T("baja"), y=1000, dur=1.2)
    return [ground, hero.element(s.duration)]

composition = board.build(captions="bold_pop")
design = board.sound_design(narration=voice)   # then add ladders and extras
```
- `Actor`: `y` is the ground line, sizes are relative to `size`; `body` is any list of elements drawn upward from (0, 0).
- Draw floors and skies about 3× wider than the frame, so shakes, whips and pull-outs never show an edge.
- `Layered(base, *anims)` combines several animations on one property.

## Timing comes from words
```python
from vectorframes.align import load_words
from vectorframes.captions import caption_elements, find_phrase
words = load_words(HERE / "words.json")
T = lambda phrase, after=0.0: find_phrase(words, phrase, after=after)[0]
cuts = [0.0, T("Eso se acabó"), T("el motor"), ...]           # scene starts on words
```
Scenes use local time: inside a scene builder use `tl = lambda p: T(p, after=t0) - t0`.
Cut about 0.08 s before the word, so the image arrives with the consonant.

## Elements and animation
- Shapes: `Rect`, `Ellipse`, `Path`, `Text`, `Group` (children; nested transforms). Drawn around their origin (pivot).
- Animatable: x, y, rotation, scale_x, scale_y, opacity. Values are numbers or `Anim`.
- `keys((t, v), (t, v, ease))`, `pop_in(t)`, `loop(..., mode="cycle"|"pingpong")`, `wiggle(freq, amp, seed=)`, `stagger(n, t0, step)`.
- Eases: `snappy`, `punch` (overshoot), `smooth`, `anticipate`, `back_out`, `elastic_out`, `bounce_out`, `hold`, or a cubic-bezier tuple.
- `vectorframes.shapes`: `pixel_art(rows, palette)`, `iso_box`, `camera(...)` (punch-in/shake on the frame centre),
  `visible(t0, t1)` (hard on/off), `flash(at)` (cut flash).
- Captions: `composition.overlay(*caption_elements(words, "neon", y=1500, keywords=[...], until=duration))`.
  Overlays live in global time above all scenes.

## Craft checklist (self-review before gate 3)
- Every scene has continuous motion (camera drift, loop, wiggle); nothing frozen > 2 s.
- Element entrances use overshoot (`punch`/`back_out`) and anticipation; exits are faster than entrances.
- Hierarchy: one hero per moment; secondary items smaller, dimmer or delayed (`stagger`).
- Element ids are unique per scene (the compiler raises on duplicates).
- Text inside the safe area; captions don't collide with scene text (look at the sheets).
- `python -m vectorframes preview <slug>` and `review <slug>`, then LOOK at the PNGs; fix the weakest scene first.

## Render
```
python -m vectorframes lint   <slug>
python -m vectorframes render <slug>      # projects/<slug>/build/video.mp4; prints size, duration and audio
```
`render` refuses scenes that still show a placeholder. Register every `@board.scene` above `board.build()`.
Python is the single source of truth: every frame is baked, so the HyperFrames render matches the preview.
Never commit a build/ folder or any MP4.
