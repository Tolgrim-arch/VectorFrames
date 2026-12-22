---
name: vf-giant-props
description: Contains the giant hands and the giant pencil, magnifying glass, eraser and magnet for animations (Mano Gigante, Lápiz Gigante, Lupa Gigante, Goma Gigante, Imán Gigante), ready to use. Use whenever the user names one of them, or asks for an animation in which something is grabbed, carried, dropped, pressed, flicked, written by hand, underlined, circled, crossed out, rubbed out, attracted, repelled or enlarged ("utiliza la Goma Gigante para borrar las palabras finales", "que una mano se lleve la palabra", "que un lápiz lo escriba"), in a video, a GIF or an animated SVG. Do not draw these things again.
---

# Giant hands and giant things

They exist, drawn and animated. You give orders with a second and a place; never draw a hand, a pencil or a magnet yourself.

| The user says | Class (`from vectorframes import ...`) | Orders |
|---|---|---|
| **Mano Gigante**, giant hand | `BigHand` | `grab` `bring` `move` `release` `throw` `leave` `tap` `flick` `pose` · `use(tool)` holds one of the four below |
| **Lápiz Gigante**, giant pencil | `BigPencil` | `write` `draw` `arrow` `underline` `circle` `cross` `reveal` |
| **Goma Gigante**, giant eraser | `BigEraser` | `erase` (whole, or `words="the last ones"`) |
| **Imán Gigante**, giant magnet | `BigMagnet` | `move` first, then `pull` `drop` `push` |
| **Lupa Gigante**, magnifying glass | `BigLens` | `look` `move`; `inside=` for what only the glass shows |

Pictures of all of them with their names: README.md, "Tools". The user points at those names.

## From the request to the animation
1. **Which thing.** The one named. If only the action was named: take away or change → hand; add or point out → pencil; it is not true any more → eraser; gather or lose → magnet; small or hidden → glass.
2. **Alone or in the hand.** "Mano Gigante con la goma": in the hand. "Goma Gigante": alone, unless somebody in the story does it.
3. **Read the reference** (below) of what you use, copy the nearest recipe, change words, colours and seconds.
4. **Look at it**: `python -m vectorframes preview file.py --count 12`. Is what matters readable before and after? Does the hand cover it at the moment of reading?

## A complete file
"Utiliza la Goma Gigante para una animación de borrar las palabras finales":
```python
from vectorframes import BigEraser, BigHand, Composition, Scene, Text

D = 3.8
line = Text("line", text="Tu juego es tuyo para siempre", x=540, y=860, size=66, fill="#22304a", weight=900)
eraser = BigEraser("eraser").erase(line, words="para siempre", at=1.2).leave(at=2.8)
composition = Composition(scenes=[Scene("s", D, background="#8fc1b5", elements=[eraser.element(D)])])
# in the hand:  elements=[BigHand("hand", arm="right").use(eraser).element(D)]
```
`python -m vectorframes gif file.py` makes the GIF, `draw file.py` the animated SVG, and in a video the same lines go in a scene of video.py, with `at=s.T("word")` and `s.duration`.

## More recipes
```python
BigHand("h", arm="right").grab(word, at=1).leave()                                             # takes a word away
BigHand("h", arm="top right").grab(ana.element(D), at=1).move(800, 560).release(fall="back").leave()    # puts a person in another place
BigPencil("p").write("GRATIS*", 540, 860, 230, at=0.6).underline().leave()                     # writes and underlines
BigPencil("p").circle(part(line, "no reembolsable"), at=1).leave()                              # circles some words of a line that is in the scene
BigMagnet("m").move(540, 640, at=0.2).pull(*coins, at=1.1).leave(at=2.4)                       # takes the coins
BigLens("l", page, inside=[secret], paper=BACKGROUND, zoom=2).move(380, 640, at=0.2).move(540, 988).leave(at=3)   # finds what was hidden
BigHand("h", arm="bottom right").use(tool).element(D)                                          # any of the four, in the hand
```
`part(text, "words")`, from `vectorframes.bigtools`, is the box of some words of a `Text`: for the pencil, the glass or your own drawing.

## The four mistakes
- **Twice in the scene.** The thing draws what it touches: `line`, `coins` and `page` above are not added to the scene. The exception is what the pencil only points at (`underline`, `circle`, `cross`): that is added, before the pencil.
- **Orders after `use`.** First the whole choreography of the tool, then `hand.use(tool)`, and only the hand goes to the scene.
- **No time to read.** Half a second before the contact and 0.3 s after the last stroke.
- **Everywhere.** One or two scenes, where the story turns. A gesture on every sentence says nothing.
