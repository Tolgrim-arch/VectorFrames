---
name: vf-news-short
description: Makes a WHOLE short about news or a controversy (polémica, noticia, tendencia, escándalo, demanda, cierre o despidos de una empresa de videojuegos, tecnología o cultura general) - 32 seconds without a voice, on the beat of the music, in a perfect loop - what it did to somebody, the fact on a front page with its source, what came after date by date, the best reason of each side on a pair of scales, how the matter stands today and what whoever watches can do. Use whenever the video tells something that happened, a dispute between a company and its players or users, a trend, or a polemic. It gives the commands, how to research without accusing, the map of the 64 beats, a film that already works to begin from, the pieces (front page, stamps of certainty, calendar, scales, goal), the variant for a trend and the review.
---

# News and controversies, whole

A piece of news is watched for what it does to whoever watches, and is believed for what it admits not to know. Anger gets one view; a fact that can be checked gets the channel.

## 1. Begin
```bash
python -m vectorframes new the-crew --language es --request "un short sobre la polémica de Ubisoft con The Crew"
python -m vectorframes status the-crew          # after every step: it says what is next
```
`new` prints `Recipe: short about news or a controversy`. If it does not, because the words were others: `--style vector-irasutoya,pixelbeat --format pulse --request "short de la noticia: <their words>"`. If they ask for a voice or for another style, this is not the recipe (`vf-video-workflow`): the pieces of section 5 serve all the same.

**video.py is already a whole film**: a game that was switched off. Look at it first (`preview <slug> --beats 3.3 5.6 8.6 13 18.5 25.5 30 36 40 50 57.5`). Then tell YOUR story with it, part by part, and delete its line `# STARTER:` when nothing of that one is left. It shows how the parts are joined; **none of its facts goes into your film**.

## 2. Facts first, and slowly
Read `vf-research` and, always, its reference: `python -m vectorframes read vf-research disputes --project <slug>`.
1. **Look for the end before the beginning.** Search what happened LAST ("ruling", "withdrawn", "reversed", "2026"). Many controversies told as alive are closed: the lawsuit about the game of the starter had been withdrawn long before, and the articles that a search finds first still tell it as open. That is why it is not in the film. What you could not find out is said: NO SE SABE.
2. **Open the source of the source**: the statement of the company, the filing, the page of the institution. An outlet is the source only of what it found out by itself.
3. Write a table in research.md: claim, who says it, link, date, and which stamp it deserves (section 5). Without a stamp it does not enter.
4. **The best reason of each side, in words that it would sign.** If the company did not answer, look for what its trade association says; if there is nothing, "no respondió" is a fact as well.
5. Look for the thing that everybody gets wrong (what they do not ask for, what never was in the contract). It is worth more than one more outrage.
- Companies and institutions by their name. **Persons, only if they are public and for what they did in public**; never an employee, a player or a moderator. No photograph, no caricature and no face of a real person: whoever speaks for a company in the film is nobody in particular.
- Never a motive ("para ganar más"), a crime that no judge has declared, nor a figure without its period. "Según" is not a shield: if it is false, repeating it is too.
- Deaths, abuse, minors: this format, with its music and its faces, is not for them. Say so to the user and offer another one.

`check` refuses a sign with a figure that is not in research.md.

## 3. The map, in beats.md
32 s, 120 bpm, 64 beats.
| Beats | What is seen | What is heard |
|---|---|---|
| 0..8 | **the blow**: somebody enjoys the thing; at 5 it is taken away. The question is on frame 0 and is about whoever watches | the chase; at 5 it stops dead |
| 8..16 | **the fact**: a front page lands: who, what, when, its source. At 12 the stamp | thump; clank |
| 16..32 | **what came after**, in order: the calendar jumps to two or three dates, and ONE thing happens in each | a page and a thump per date |
| 32..44 | **the two sides**: the scales lean at 34 and at 38, and stay level at 42 | nearly no drums; the band stops at 42 |
| 44..52 | **today**: three lines with their stamps, one of them "no se sabe", and the date | it opens, major |
| 52..60 | **what to do**: something that can be checked tonight | bells; wrong |
| 60..64 | the first scene has already begun; the question opens at 61 | the first bar |

Choose for your story: who suffers it and what is taken from them, the action of each date, what lies on each pan, the three lines of today. Keep 0, 5, 8, 32, 42 and the loop.
| Kind | The blow, 0..8 | What lies on the pans |
|---|---|---|
| a price goes up | the coins on the counter are no longer enough | what it costs to make / what it costs to buy |
| dismissals | a desk is emptied, one lamp after another | the accounts / the work already done |
| a game that came out broken | the hero falls through the floor | the date that was promised / what was paid for |
| a rule or a ban | the door shuts on somebody in the queue | what it protects / what it leaves out |
| an AI that used works of others | the drawing leaves through the window | what it learns / who drew it |

**A trend or good news** has no two sides. 32..44 becomes *why now*: three causes on the belt of `vf-repo-short` (`belt`), and one line of today says what may end it. **A question of culture** ("¿por qué...?"): the same, with the popular answer stamped DESMENTIDO at 12.

## 4. Say it so that nobody can complain
- The signs tell facts with a verb: "UBISOFT CERRÓ THE CREW", not "UBISOFT TRAICIONA". No adjective for the company; the picture of what somebody loses says it better.
- Who says it goes in `note=`: "según PC Gamer", "Comisión Europea". One source per sign.
- "Por ahora", "según", "acusan de": these words are part of the fact. Without them it is another fact.
- The two sides argue with each other, not with the camera: `boss.facing(leo, profile=True, mutual=True)`; at 42 they turn to us. The same seconds, the same size and a decent face for both sides. The scales end level: whoever watches decides, and comments.
- The question of frame 0 has a true answer, and the film gives it. "¿Pueden apagar un juego tuyo?" can be answered; "¿Es Ubisoft la peor empresa?" cannot.

## 5. The pieces
In look.py they are already `look.<piece>`; in another video, `from vectorframes.news_pieces import ...`. Times are seconds of the scene, `s.at(beat)`.
```python
look.front_page("fp", ["Ubisoft apaga", "The Crew"], a(8), date="31 MAR 2024", source="Fuente: PC Gamer", picture=pic, x=540, y=880, w=760)   # it arrives turning: draw it at the end of the scene before too
look.stamp("st", "confirmed", a(12), w=380, x=580, y=1030)
look.calendar("cal", [("2024-04", a(16)), ("2026-06-16", a(27))], w=230, x=235, y=780)          # the page flies off on each second
look.goal("go", 1294188, 1000000, a(22), a(25), label="hacía falta 1 millón", w=400, size=78, x=580, y=700)
look.balance("ba", left, right, [(a(34), -1), (a(38), 1), (a(42), 0)], w=640, x=540, y=1140)    # -1: the left one weighs more
look.verdict("r0", "¿Hay ley nueva?", "no", a(45), x=450, y=700)                                # the next one 140 lower
```
| Stamp | When |
|---|---|
| `confirmed` | a document, a ruling, an official statement, a recording |
| `one-side` | one party says it; its sign or balloon (`v.say(a, b, text, "leo")`: it finds its place) carries the other one too |
| `ongoing` | announced or in process, not finished |
| `unknown` | you looked for it and it is not known |
| `rumour` | only if the film is about the rumour |
| `denied` | shown to be false, and by whom |
| `no` | the answer to a question of the row |

Another language: `text="CONFIRMED"` (`word=` in `verdict`), `language="en"` in the calendar.
- **Do not draw the real game, logo, interface or front page**: an invented game does the same thing. The name is written; the brand is not copied.
- Places: `news-set` for the fact, `gamer-room`, `studio-office`, `server-room`, `convenience-store`... for the blow (`python -m vectorframes place`), always inside `still(...)`.
- What breaks can come from other tools: `vf-faults` (a blue screen, a blackout), `vf-destruction`, `vf-maps` (where), `vf-timelines` if there are more than three dates.
- **The song** (`vf-composing`): `case` in minor, `stops=[(5, 2.75), (42, 2)]`, `WEIGH` for the scales, `OPEN` for today. Write another tune: `TUNE`, root and chords.
- **The loop** is ONE shot seen from two places: `looped(s, 60, switched_off)` at 0 and at 60.

## 6. Look, review, deliver
`check`, `boards` (open every sheet), `critique <slug> pulse`, `render`, `rhythm`. Besides the questions of the review:
- Read each sign as the lawyer of the company, and then as the angriest player: what does each one object to? Correct it, or have the document at hand.
- Is something alleged told as proven? Does a sign say more than its source?
- Is it said how the matter stands today, with the date on screen? Did you search for the last news again just before the render?
- Cover the signs: is it understood who lost what, and that there are two sides?
- If the news changes after it is published, the film is false: tell the user which line to watch.
- `rhythm` says "closes on itself", 32.00 s and a tempo of 120. Nobody has listened to it: say so.

Weak: an angry face beside a logo, and "¡INDIGNANTE!". Strong: he is winning the race, the screen goes black, and what the shop calls "comprar" is weighed against what the contract says.
