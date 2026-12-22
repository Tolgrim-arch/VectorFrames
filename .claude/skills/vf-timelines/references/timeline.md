# The line of time (Línea de Tiempo)

What happened, in order, each date on the word that says it. See its five forms: `python -m vectorframes preview examples/chronology.py --count 25`.
Not to be confused with `vectorframes.motion.Timeline`, which orders animations.

```python
from vectorframes import Chronology, Event
story = Chronology("story", [
    Event("1972", "Magnavox Odyssey", "La primera consola para el televisor.", art=odyssey),
    Event("1983-07-15", "Famicom", art=famicom, color="#b03a40"),
    Event("2027", "La siguiente", sure=False)], form="road", color=RED, ink=INK, muted="#c9c1b0")
story.play(at=[s.T("setenta"), s.T("Famicom"), s.T("siguiente")]).whole(at=s.T("historia"))
return [story.element(s.duration)]
```

## Which form
| `form` | The user may say | What it says | Dates |
|---|---|---|---|
| `"road"` | camino | One thing after another; each date opens with its text and drawing. The one for telling. | 3 to 14 |
| `"tape"` | cinta | True time under a needle, with the figure rolling: a long wait is *seen*. | 3 to 10 |
| `"path"` | sendero | A road seen whole, with somebody who travels. Only date, title and drawing. | 3 to 8 |
| `"depth"` | horizonte | Dates come from far away; what is next is a "?". Suspense, travel. | 3 to 6 |
| `"lanes"` | épocas | Periods side by side, true to the dates: who lived at the same time. | 2 to 8 rows |

If the duration is the point ("thirteen years without a new one"), `tape`; if it is who overlaps whom, `lanes`. In `road`, `path` and `depth` the distance means nothing: write the time with `gaps=True` (`road`, `tape`).

## Event
`Event(date, title="", text="", art=None, color=None, until=None, lane="", sure=True, label="", short="")`
- date: `1997`, `"1997-10"`, `"1997-10-21"`, `"1997-10-21 14:32"`, `"14:32"`, `"44 a. C."`. Write only what you know: it is never shown more exact than that. What all of them share (the year, the day) is not repeated on screen, so say it in a title.
- `art`: any element, at any size (a drawing, `Picture`, `load_svg`, a character); it is measured and fitted. Do not add it to the scene as well.
- `sure=False`: a rumour or an announcement: hollow mark and the label "por confirmar" (`note=` changes it). Use it: a date that has not happened is not a fact.
- `until=` and `lane=` for `lanes`. `label="Hoy"` instead of the date. `short=` the title where there is little room.

## Orders (`at` = the second in which the date arrives: put it on the word)
- `play(at=0.5, every=1.4)`, or `play(at=[...])` with the second of each one.
- `go(which, at, dur=None)`: a date, a title or a number from 0. It can go back, and the line rewinds: "to understand it, back to 1997". `tape` and `lanes` also stop at a date without an event: `go("2015", at=4)`.
- `whole(at)`: all of them. As the last order it also tells the ones that had not arrived. In `tape` it says how much time went by. First in the video, it presents the dates and keeps the rest secret.
- `point(which, t)`: where its mark is, for `BigHand.tap`, `sparks` or a camera. `arrivals()`: `(second, title)` of each one, for the sound.

## Look
- `color` what has passed, `muted` what has not, `ink` text, `card` plates and hollow marks: from your palette. `title=78 body=46 thick=12 family= finish=`.
- `ahead`: before a date arrives, only the date is seen (`"dates"`); `"titles"` tells them, `"nothing"` hides them.
- `area=(x0, y0, x1, y1)`: by default it leaves the captions and the interface free. `frame=(1080, 1080)` for a square. `lang="en"`.
- `runner=`: who goes along the `path`, drawn looking to the right. `lanes={"Sony": BLUE, "Nintendo": RED}`: colours and order.
- `odometer(id, anim, clock=False, size=)` (`vectorframes.chronology`): the figure that rolls, alone, for any year or hour.

## Traps
- Seven dates in ten seconds are not remembered. Choose the ones that change something, and leave each one at least 1.2 s.
- A title is two to four words and `text` one line: the voice tells the rest.
- Draw something for the dates. A line with only text is a slide.
- One line in a video, or the same one that comes back: define it in look.py and give each scene its orders.
- `depth` draws only the road: put behind it a sky and a ground whose horizon is 3 % below the top of the area.
