---
name: vf-video-build
description: Use whenever writing or fixing look.py or video.py, drawing scenes from pieces, timing on words, frame-by-frame checks, lint, render and MP4 verification. The implementation reference.
---

# Building the video

The creative decisions are already in art.md and storyboard.md. Implementing means keeping them. If one turns out to be impossible or bad when you see it, change the document first (that reopens its review) and then the code: the two must describe the same video.

## Structure
- `look.py`: palette, curves, type sizes and **pieces** (functions that return elements). Everything that appears in two scenes lives here. Reuse or combine pieces from `python -m vectorframes styles` and `python -m vectorframes tools` instead of rebuilding complex props or textures from scratch.
- `video.py`: one function per scene that places pieces and gives them movement. The storyboard already does cuts, camera, transitions, on-screen text and acting; don't program them by hand. Before writing manual `keys(...)` for entrances, accents, 3D parallax, shaders, deformation, hand-drawn marks or transitions, check `python -m vectorframes moves` (`vf-motion-fx`).
```python
from vectorframes import animate, keys
from vectorframes.moves import breathe, punch

@board.scene("permiso")                       # the scene's name in storyboard.md
def permiso(s):                               # local time: starts at 0, s.duration, s.T("word") = when it is said
    t = s.T("servidor")
    disc = animate(look.disc("disc", r=420), breathe(), punch(at=t))
    disc.x = keys((0, 1300), (0.9, 760, look.EASE))
    thread = look.thread("thread", slack=keys((t, 0), (t + 0.5, 1, "in")))
    return [look.counter("counter"), look.door("door", light=0.2), thread, disc]     # back to front
```
Build in this order: background and masses → subject in its key poses → `boards` → movement of the main event (with `vf-motion-fx` / `moves`) → secondary → `preview --from --to`. Don't animate a composition that does not work still.
A figure or object that will be repeated or is hard to recognise (people, vehicles, animals, hands) is drawn alone first, large and small, and shown to someone who has not read the storyboard: "what is this?" Only then place it in the scenes. Redrawing it after fourteen scenes costs a review round each time.

## Look at what you made
You cannot judge code; open images. After each scene: `boards` (composition) `preview <slug> --from A --to B` (movement) or `preview <slug> --at 0.8 27.5 39` (exact moments, large). With a lit 3D place add `--real`: the browser paints it as in the video, and in a fraction of the time. When something looks wrong, name what is wrong in the picture before touching numbers.
`look` and `boards` also print measured problems: text out of the frame, under the platform's interface, too small, colliding or without contrast. They are facts; fix them or change the design. An empty list does not mean that the picture is good.
`python -m vectorframes safe <slug>` (also an MP4 or a picture) draws TikTok, Reels and Shorts over your frames and lists the texts that they hide: open its image before the final gate. A word that is only texture, such as a poster on a wall, takes an id that starts with `deco`.

## Render
```
python -m vectorframes review <slug>     # review/scene_*.png for the final gate
python -m vectorframes critique <slug> final
python -m vectorframes lint <slug>
python -m vectorframes render <slug>     # build/video.mp4, measured with ffprobe, and production.md
```
`render` stops when a check has errors, a review has not passed, the voice is not timed or a scene is not drawn. `--quality draft` gives a preview at any point. `--skip-story-check` exists for tests of the tool and is recorded; it is not a way to deliver.

`references/api.md` has the exact signatures, and `references/kit.md` the ready pieces (people with poses, relative timelines, split text, isometric solids, devices, pixel art, textures): look there before drawing one from scratch. If something is not there, look in `vectorframes/`; never guess an argument.

## Horizontal 16:9 (tested 2027-01-01)
- The engine renders any size: `Composition(1920, 1080, 30, scenes)` with the name `composition` at module level. `examples/horizontal_test.py` is a working 56 s example.
- The pipeline is vertical by default: `Composition` and `Storyboard.build` default to 1080x1920, `project.py` writes "9:16" and `Length: up to 60 s`, and the safe-area overlays (`platforms.py`) only apply to 9:16. For 16:9 pieces, make coordinates relative to the frame, and do not use the 1080x1920 helpers (`irasuto_props` stage, room, town) without passing `w`/`h`.
- `Rect`, `Ellipse` and `Text` take their centre as `x`/`y` by default. A bar that starts at `left` is drawn at `left + w/2`.
- Length: `story.parse_length` reads "5 min", "3 min 30 s", "1:30" and "60 s" (fixed 2027-01-01; before, "5 min" was read as 5 seconds).
- Measured on the test: `render --quality draft` 56 s video in 1 min 30 s; `--quality standard` in 1 min 29 s, 1920x1080, 30 fps, H.264, 390 KB, no audio. Times are from a container with no GPU; expect them to grow with more elements and with voice.
- Not yet done: `new --format landscape`, landscape layouts for places and characters, long-form chapters and music longer than 32 s.
