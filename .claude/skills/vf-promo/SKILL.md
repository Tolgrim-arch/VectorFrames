---
name: vf-promo
description: Makes a whole advertisement without a voice, a product built layer by layer, a price that falls, seals, brand and deadline, on its own song. Use for ads, offers, discounts, product or brand reels.
---

# Anuncio de Producto: first hunger, then the price

An advertisement of 15 to 20 s in which each scene is one idea and the picture falls on a song that the same file composes. It does not need research, script.md or storyboard.md.

## Begin from one that works
```bash
cp examples/promo.py examples/<brand>.py                                          # 18.7 s, 6 scenes, music and sound: a burger with a drink at half price
python -m vectorframes preview examples/<brand>.py --count 40 --width 300         # open the sheet
python -m vectorframes dissect examples/<brand>.py                                # where nothing strikes, before rendering
python -m vectorframes song --over examples/<brand>.py --level 0.85 -o /tmp/<brand>/mix.m4a     # its own song and every strike over it; change the path at the end of the film too
python -m vectorframes music analyze /tmp/<brand>/mix.m4a
python -m vectorframes render examples/<brand>.py --parts -o /tmp/<brand>/film.mp4
python -m vectorframes dissect /tmp/<brand>/film.mp4 && python -m vectorframes safe /tmp/<brand>/film.mp4
```
Change in this order: the brand, the prices and the colours; the product; the words; the song (`TUNE`, chords, sections). Keep the shape of the scenes until yours has a better reason. Another brand with the same tune and the same scenes is the same video twice.

## The shape, in beats of 128.6 bpm (a beat is 14 frames exactly)
| Beats | Scene | What it does |
|---|---|---|
| 0..4 | a question of one word, which is eaten | the need, before the product: in the first frame it can already be read |
| 4..12 | the product is built, a layer on each beat, with its name | desire. The last layer is the largest blow |
| 12..18 | the second product, doing what it does (it fills, ice falls) | a change of rhythm: something continuous |
| 18..22 | both meet | the offer without words |
| 22..30 | the old price, crossed out; a roll of drums and half a beat of air; the new one throws it down | the turn. Each figure is whole for 0.7 s |
| 30..40 | brand, product, price, deadline, seal; everything dances on the beat | the last 3 s hold everything that must be remembered |

## The pieces (`vectorframes.promo`)
| Piece | For |
|---|---|
| `burger(id, w, lands=[...], stack=, apart=)` | layers that land and flatten those below. `stack` chooses and repeats them: bottom patty cheese onion tomato lettuce top. `apart` opens it |
| `bites(id, [(second, x, y, r)], color)` | mouthfuls of a word or of a product, in the colour of the background; only over a flat one |
| `price(id, before, after, at=, cut=, now=)` | the three blows of an offer |
| `seal(id, [large, small], at, beats=)` | a notched seal that turns behind its words |
| `marquee(id, text, y, angle=, speed=, at=)` | bands of running words: scenery, never the only place of something important |
| `Glass(..., full=0.86)` of `tricks`; `can` of `irasuto_drinks` | drinks, full or that fill: `.pour`, `.drop(ice, at)` |

Another product: a list of functions that draw its layers, as in `promo.LAYERS`, and not a new engine. Words that fill the frame are `word` (`vf-lyrics`); joins, backgrounds and cameras, `vf-kinetic`; what flies and lands, `perform` (`vf-elastic`).

## The song and the picture share a clock
`ck = Clock(1800 / 14, bars)`, `c = Cuts.on_clock(ck, [0, 4, 12, ...])`: `c.long(k)` lasts scene k. Any tempo of 1800 / n gives whole frames (15 = 120 bpm, 14 = 128.6, 13 = 138.5).
`Song(..., front=2)` brings melody and chords forward: here the music leads, and a phone plays little under 200 Hz. `builds` ends on the new price and `stops` leaves air before it.
`song --over` measures each strike against the music, raises those that would be covered and, for the large ones, makes the song give way. If it names one that is still covered, take instruments away there, or do not land two things within 0.1 s.

## Colours of a brand
Two strong ones and white: each scene has one as its place, another as its word, and they change turns with `flip` on the beat. Never more than three changes in a second. The product keeps its real colours: it is what stands out.
What is written has contrast with the place **at every moment**: yellow letters over a red place with a yellow `backdrop` vanish when a cloud of it passes. Use for the backdrop a tone of the place.

## An honest offer
The percentage comes from the two prices (4.990 is half of 9.980). Real brands, prices and dates are those that the user gives; none is invented for them. An invented brand: search its name before, and say in small letters that it is fictitious.

## Traps
- A glass that fills: its stream passes behind the title, so draw the drink before the word.
- A word of capitals with Ñ, Á or ¡ needs more air above: with `punch_in` its tilde leaves the frame.
- Seals and prices under y 840 stay left of x 780 (the buttons of the apps).
- `render` stops if the shell that launched it ends (`nohup ... &` is not enough): leave it in the background task of your agent, or wait for it. With the same `-o`, `--parts` repeats only the scenes that changed.
- Nobody has heard the song: say what was measured.
