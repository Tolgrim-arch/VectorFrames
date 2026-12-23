# Lines by hand and tricks

## Trazos a Mano
```python
from vectorframes.bigtools import part                    # the box of some words of a Text
from vectorframes.strokes import arrow, ink, mark, scribble, sparkle

elements=[mark(part(line, "gratis"), "highlight", at=0.3, color=GOLD),      # the marker goes under the letters
          line, mark(part(line, "gratis"), "circle", at=s.T("gratis"), color=RED), mark(old, "scratch", at=2.0),
          arrow("a", (330, 800), (460, 545), at=1.2, bend=-0.3), ink("wave", "M0 0C80 -60 160 60 240 0", at=1, x=300, y=900)]
```
Kinds: `underline double zigzag circle box cross strike scratch check burst surprise highlight`. The first argument is an element or a box `(x0, y0, x1, y1)`.
- They draw themselves with the pressure of a brush and stay alive (`boil=7` redraws per second; 0 = still). `leave=3.0`: they are erased from their beginning.
- `width`, `color`, `dur` and `seed` (another hand). `ink` turns any path into such a line; `taper=0` is a felt pen.
- A mark says "look here" or "this is false". One for each idea; the circle on the word when the voice says it.
- A pencil that is seen writing is `Lápiz Gigante` (`vf-giant-props`); an outline that trembles during the whole scene, `moves.scribble`; colouring a drawing in, `tricks.scratch`.

## Trucos Visuales
```python
from vectorframes.tricks import Glass, Liquid, bars, curtains, iris, peel, scratch, shatter, slice_, splash, spotlight, unroll, zipper

glass = Glass("g", 330, 520, "#f2a33c", shape="mug", foam="#fff4d8", x=540, y=1300).pour(0.4, 1.4, 0.8).slosh(2.4)
glass.drop(ice("i", 90), at=2.4, x=-40, deep=12)                              # falls in at 2.4 s, splashes, comes up and floats with the waves
heart = Liquid("l", HEART, "#d9553f", x=540, y=800).pour(0.5, 1.6, 0.9)      # any closed outline; letters: outline.text_path("AGUA", 300)
elements=[truth, peel("sticker", [old_price], at=s.T("pero"))]              # what is under it is an ordinary element
```
| It means | Trick |
|---|---|
| It fills, a goal, a percentage | `Glass`, `Liquid`: `level` is the exact figure |
| Let us see what is inside | `zipper`, `curtains`, `peel`, `scratch`, `unroll` |
| It is over, it is broken | `shatter`, `slice_` |
| Only this matters | `spotlight` |
| Another chapter | `splash`, `bars`, `iris` |

- **Arguments**: `python -m vectorframes moves tricks`, or one name.
- **`zipper`, `curtains`, `iris`, `spotlight`, `splash`, `bars`** cover a frame of `w` x `h`, with their origin in its upper left corner; in a square frame give `h=1080`. `close=True` does the first two backwards.
- **Transitions over a cut** go in global seconds in `composition.overlay(...)`, centred on it: `splash("s", cut - 0.42, 0.84)`, `bars("b", cut - 0.4, 0.8)`, `iris("i", cut - 0.5, 0.5, x=, y=, hold=0, back=0.45)`. One kind for the whole video, and only between chapters.
- **`shatter`, `slice_`, `peel`** receive what breaks and draw it. `shatter` repeats it in each piece: a word, a card, a flat screen; not a landscape.
- **`Liquid` with a vessel that moves**: `lean=` the same `Anim` as its rotation keeps the surface level; `.slosh(t)` when something hits it.
- **Time to enjoy it**: 1 to 1.5 s and nothing else moving. One trick for each video is a memory; six are a catalogue.
