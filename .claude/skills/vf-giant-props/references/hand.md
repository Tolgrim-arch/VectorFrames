# The giant hand

A flat hand with joints in every finger, in the colours you choose, that comes from outside the frame and handles what is in the scene. See it: `python -m vectorframes preview examples/bighand.py --count 16`.

**What it is for.** It says that somebody decides: a company that takes your game away, an author who corrects a word, luck that puts someone somewhere else. Use it where the story turns, in one or two scenes. If nobody decides anything, the thing can move on its own.

```python
from vectorframes import BigHand
hand = BigHand("hand", arm="top right", skin="#e8a27c", sleeve="#22304a")      # one per scene and per arm
hand.grab(ana.element(s.duration), at=s.T("quita")).move(800, 560, dur=0.6).release(fall="back").leave()
return [floor, hand.element(s.duration)]
```
**The hand draws what it touches.** Never add that element to the scene as well: it would be there twice (duplicate id). Its place among the layers is that of the hand.
**Positions are where the fingers close**, in the coordinates of the scene; you never calculate the arm. `at` is the second in which the contact happens: put it on the word.

## Orders (they chain; without `at`, when the one before ends)
- `grab(el, at, how="pinch", by=None, dur=0.55, swing=0.45, hang=False)`: comes and closes at `at`. `how`: `"pinch"` index and thumb; `"grip"` the whole hand, for thick things; `"drag"` the fingertip on top, as on a touch screen.
  `by`: `"top" "bottom" "left" "right" "centre"` or a point (x, y); on its own it chooses the side of the arm. `swing`: 0 stiff to 1 loose. `hang=True`: the weight goes under the fingers, for a card taken by its corner.
- `bring(el, at, ...)`: enters with it and has it at `at` in the place where you drew it. Then `release()`.
- `move(x, y, at, dur=0.6)`: with what it holds; `x` or `y` may be left out.
- `release(at, fall=0)`: stays there, straight; `fall=300` falls 300 px and bounces; `fall="back"` to the height at which it was taken (people return to their floor). `throw(at, to=(1500, -900))`: leaves with that speed in px/s.
- `tap(x, y, at)`: the fingertip touches at `at`. Shrink the button on the same frame. `flick(el, at)`: the finger sends it out of the frame.
- `pose(name, at)`: relaxed open reach pinch spread grip point fist thumb cocked; or your own angles: `pose({"like": "point", "thumb": (20, -10, 0), "wrist": 15})`. Three joints per digit (`index middle ring pinky thumb`), positive towards the palm. The orders above already put theirs.
- `leave(at)`: goes out the way it came, with what it holds. Afterwards it can come back with `grab` or `bring`.
- `use(tool)`: holds a giant pencil, eraser, magnet or magnifying glass, which does its work in the hand: `references/tools.md`.

## Look
- `arm`: top, top right, right, bottom right, bottom, bottom left, left, top left, or degrees. From above for people and hanging things; from a side for words; from below to tap. A thumbs-up is only upright with `arm="right"` or `"left"`.
- `skin sleeve cuff shade` colours, `sleeve=None` bare arm, `cuff=None` no shirt. A cartoon glove: `skin="#ffffff", shade="#c9d3e6"`. `finish="gouache"` or another handmade surface. `size=1.25`: 1.7 fills half the frame.
- The skin has to separate from the background in grey, as any subject.

## Traps
- Text: the fingers cover about 60 px of the end by which it is taken. Take it by the side that has already been read, or put it on a card.
- What is held has to be still inside: use the hand to move it, not its own `x`, `y`. Its face, arms and colours can move.
- A person who is lifted reacts: `feel("scared")` and `pose("cheer")` 0.1 s after the contact, not before.
- Two hands: two `BigHand` with different ids. One takes the lie away, the other brings the truth.
- Leave 0.2 s of stillness between the contact and the lift: that is what gives weight. A sound on the contact, not on the arrival of the arm.
- Every moving finger is stored frame by frame: a hand that changes pose all the time makes the page heavier (about 50 KB per second), one that travels with a fixed pose does not.
