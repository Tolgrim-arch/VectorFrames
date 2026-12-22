# Giant things: pencil, eraser, magnet and magnifying glass

Four big flat objects that do what they are for, in the hand of `BigHand` or on their own. See them: `python -m vectorframes preview examples/bigtools.py --count 20` (in the hand) and `examples/tools.py` (alone).

**What each one says.** The pencil: somebody adds, promises, points out. The eraser: it was a lie, it was cancelled. The magnet: something takes what is yours, or gathers what was scattered. The glass: look closely, this was hidden. One per video, where that happens; if the same thing would be understood with a cut, cut.

```python
from vectorframes import BigEraser, BigHand, BigLens, BigMagnet, BigPencil
pencil = BigPencil("pencil").write("GRATIS*", 540, 860, 230, at=s.T("gratis")).underline().leave()      # 1. orders to the tool
hand = BigHand("hand", arm="bottom right").use(pencil)                                                 # 2. the hand takes it
return [title, hand.element(s.duration)]                                                               # 3. the hand draws the tool and what it touches
return [title, pencil.element(s.duration)]                                                             # or alone, without 2
```
**The tool draws what it touches** (the word it rubs out, the coins it attracts, the page under the glass): never add that to the scene as well.
**Positions are where it works**: the point, the edge, the poles, the centre of the glass. Scene coordinates; `at` is when the contact begins, so put it on the word. Without `at`, when the order before ends; without `dur`, at the pace of a hand.

## The four
- `BigPencil(id, color=, lead=, width=16, grain=True)`: each line appears under the point, with specks of lead.
  - `write(text, x, y, size=170, at, dur)`: by hand, in capitals, with ñ, accents, figures and signs. It gets smaller if it does not fit in the frame. `handwriting.strokes(...)` gives the path alone.
  - `draw(d, at, dur, color=, width=)`: any path, stroke by stroke. `arrow(a, b, bend=0.18)`.
  - `underline(what)`, `circle(what)`, `cross(what)`: around an element, some words of a line (`part(line, "gratis")`, from `vectorframes.bigtools`), a box `(x0, y0, x1, y1)` or, without it, what it has just drawn.
  - `reveal(el, at, dur)`: any drawing of yours (a tree, a console, a logo) appears as it scribbles over it.
- `BigEraser(id, color=, sleeve=, label=)`: `erase(el, at, dur, words=None, box=None, ghost=0)` really removes it, over any background, with crumbs of its colour. `words="para siempre"`: only those words of a `Text`, wherever they are in the line. `box`: only that part. `ghost=0.12` leaves a trace.
- `BigMagnet(id, color=, tips=, field=)`: first `move(x, y)`, then `pull(*els, at, stagger=0.05)`: they tremble, fly, hit the poles and go with it. `drop(fall=None)` lets them fall, out of the frame or that many px; `push(*els)` throws them away from it.
- `BigLens(id, *over, inside=[], outside=[], zoom=1.8, paper="#background", r=250)`: `over` is seen outside and enlarged in the glass; `inside`, only in the glass (the small print, the bug); `outside`, only out of it. `look(el, at)` passes over something; `move` to stop on the exact place.
  `paper` is the colour behind the drawing: without it, the glass is white.

All: `move(x, y, at, dur)`, `leave(at)`, `x= y=` to be already there when the scene begins, `size=`, `finish=`, `frame=` if the picture is not 1080 x 1920, and `tilt=` when it is alone: where its working end looks (0 down, 90 left, 180 up).

## In the hand
- `hand.use(tool)`: they come and go together. `use(tool, at=1.2)`: it takes it from where it was (`x= y=`). `use(tool, until=3)`: it lets it go there, and `hand.leave()` works again.
- The orders go to the tool and come before `use`. The hand puts its fingers, its angle and its size.
- `arm`: pencil and glass, `"bottom right"` (it covers least of what is read) or `"right"`; eraser, `"right"`; magnet, `"top"`. Whatever the hand covers has to have been read already.

## Combined
- Rub out what was drawn: `eraser.erase(pencil.sheet(), at=3)`. Add the eraser before the pencil, so that the pencil is on top.
- Several uses of one tool are orders in a row, not several tools. The magnet moves each element once.
- A character that is pulled keeps its shadow: `body = leo.element(d); floor = body.children.pop(0)`, and `floor` goes to the scene (`examples/bigtools.py`).
- For your own effects, `Group(children, mask=el)` shows the children only where `el` is, and `Group(children, hole=el)` removes them there; `el` may move, or draw itself with `draw=`.

## Traps
- What is touched has to be still at that moment. Its colours, face or arms can move.
- Leave 0.3 s of stillness after the last stroke before `leave`: that is when it is read.
- A long sentence written by hand is slow (0.12 s per letter). One to three words; the rest, in type.
- In the glass, only what fits in `2 r / zoom` px is seen: 280 px with the usual values. Put there two or three words, not a paragraph.
