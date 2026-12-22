---
name: vf-timelines
description: Contains five animated timelines, ready to use (Línea de Tiempo en Camino, a line walked date by date; en Cinta, a ruler of true time under a rolling year; en Sendero, a winding road with a traveller; en Horizonte, dates that come from far away as a "?"; en Épocas, bars of periods side by side), and a year counter that rolls. Use whenever the user names one, or asks for a timeline, a history in dates, a chronology, an evolution, a wait of years or who lived at the same time ("utiliza la Línea de Tiempo en Cinta para mostrar la espera entre GTA V y GTA VI", "cuenta la historia de Nintendo por fechas"), in a video, a GIF or an animated SVG. Do not draw a timeline by hand.
---

# Lines of time

They exist, drawn and animated: `Chronology`, in five forms. You give the dates and the second in which each one arrives; never draw the line, the marks or the figures yourself.

| The user says | `form=` | What is seen | For |
|---|---|---|---|
| **Línea de Tiempo en Camino** | `"road"` | A line goes down; each date opens with its text and drawing, and what has passed shrinks. | telling a history, 3 to 14 dates |
| **Línea de Tiempo en Cinta** | `"tape"` | A ruler of true time runs under a needle while the year rolls. | feeling a long wait, 3 to 10 |
| **Línea de Tiempo en Sendero** | `"path"` | A winding road seen whole; a car, or whoever you draw, goes along it. | summing up a journey, 3 to 8 |
| **Línea de Tiempo en Horizonte** | `"depth"` | Plates come from far away; what is next is a "?". | suspense, 3 to 6 |
| **Línea de Tiempo en Épocas** | `"lanes"` | Bars of periods grow side by side as the years go by. | who lived at the same time, 2 to 8 rows |

Pictures of the five with their names: README.md, "Línea de Tiempo". The user points at those names. `form=` also takes them: `"camino" "cinta" "sendero" "horizonte" "épocas"`.

## From the request to the animation
1. **Which form.** The one named. If none was: a duration is the point → Cinta; periods that overlap → Épocas; a secret at the end → Horizonte; a summary, or steps of a process → Sendero; anything else → Camino.
2. **Which dates.** Only checked ones (`vf-research`), three to seven, with a title of two to four words. A rumour or an announcement: `sure=False`.
3. **A drawing for each one** (`art=`): a line with only text is a slide. Any element, `Picture` or `load_svg`, at any size: it is fitted.
4. **Orders**, with the second of the word that says each date. All of them: `references/timeline.md`.
5. **Look at it**: `python -m vectorframes preview file.py --count 12`. Can each date be read before the next one arrives?

## A complete file
"Utiliza la Línea de Tiempo en Cinta para una animación de la espera entre GTA V y GTA VI":
```python
from vectorframes import Chronology, Composition, Event, Scene

D = 6.0
wait = Chronology("wait", [Event("2008", "GTA IV"), Event("2013", "GTA V"), Event("2026", "GTA VI")],
                  form="cinta", color="#ff6f91", ink="#fff4e6", muted="#5a5f8a", card="#ffffff", gaps=True)
wait.play(at=[0.3, 1.5]).go("GTA VI", at=3.6, dur=1.7).whole(at=4.9)          # slow where the wait is; at the end it says how many years
composition = Composition(scenes=[Scene("s", D, background="#1d1f3f", elements=[wait.element(D)])])
```
`python -m vectorframes gif file.py` makes the GIF, `draw file.py` the animated SVG, and in a video the same lines go in a scene of video.py, with `at=s.T("word")` and `s.duration`.

## More recipes
```python
Chronology("t", events, form="camino", gaps=True).play(at=0.5, every=1.4).whole(at=6)                    # one after another, then all
Chronology("t", events, form="sendero", runner=car).play(at=0.5, every=1.4)                              # runner: any drawing that looks to the right
Chronology("t", events, form="horizonte").play(at=0.5, every=1.6)                                        # behind it, a sky and a ground
Chronology("t", [Event("2004", "PSP", until="2014", lane="Sony"), Event("2011", "3DS", until="2020", lane="Nintendo")],
           form="épocas", lanes={"Sony": BLUE, "Nintendo": RED}).go(0, at=0.4).go("2015", at=2.5).whole(at=4)    # stops in a year without an event
Chronology("t", events, form="cinta").go(-1, at=0.5).go(0, at=2.2)                                       # rewinds: "to understand it, back to 1997"
```
The five with their drawings, to copy: `examples/chronology.py`.

## The four mistakes
- **Twice in the scene.** The line draws the `art` of each date: do not add it to the scene as well.
- **The wrong form.** In Camino, Sendero and Horizonte the distance means nothing; if the time that went by matters, Cinta, or `gaps=True` in Camino.
- **Too many.** Each date needs at least 1.2 s. Leave out the ones that change nothing.
- **More exact than what is known.** `"1997"`, not `"1997-01-01"`. A date that has not happened is not a fact: `sure=False`.
