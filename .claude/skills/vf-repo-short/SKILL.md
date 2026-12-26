---
name: vf-repo-short
description: Makes a WHOLE short about a GitHub repository, or one that recommends several (repositorio de GitHub, repo en tendencia, "recomiéndame 5 repositorios", herramienta open source) - 32 seconds without a voice, on the beat of the music, in a perfect loop - an annoyance that everybody knows, the box of the repository that lands on the desk with its card, the program seen working, how it does it on a belt of machines, its real figures with their date, for whom it is and its limit. Use whenever the video presents, explains or recommends a repository, a library, a tool or a program of GitHub. It gives the commands, the figures from GitHub (`repo`), the map of the 64 beats, a film that already works to begin from, the pieces (card, terminal, belt, counter), the variant for a list and the review.
---

# A short about a repository, whole

Who watches has never programmed. They stay for an annoyance that they have too, and for seeing it taken away; never for a list of features.

## 1. Begin
```bash
python -m vectorframes new ollama --language es --request "haz un short sobre el repositorio de GitHub ollama/ollama"
python -m vectorframes repo ollama/ollama --project ollama      # its figures, with source and date, and its README in build/
python -m vectorframes status ollama                            # after every step: it says what is next
```
`new` prints `Recipe: short about a GitHub repository`. If it does not, because the words were others: `--style vector-irasutoya,pixelbeat --format pulse --request "short del repositorio: <their words>"`. If they ask for a voice or for another style, this is not the recipe (`vf-video-workflow`): `repo` and the pieces of section 5 serve all the same.

**video.py is already a whole film**, about VectorFrames itself. Look at it first (`preview <slug> --beats 2 6.5 9 13.5 23.7 26 31 36 39 47 51 57.5`). Then tell YOUR story with it, part by part, and delete its line `# STARTER:` when nothing of that one is left. It shows how the parts are joined; it is not there to have its words changed.

If they did not say which one ("uno en tendencia"), choose it yourself: open github.com/trending with the browser or the web tool you have, see that no video of `projects/` has told it, and prefer the one whose result can be SEEN by somebody who does not program. Say in brief.md why that one.

## 2. Facts first (`vf-research`)
- `repo` gives stars, licence, languages, commits, releases and dates. They come from repo.json into the film: **never write a figure by hand in video.py**. If the network refuses, it leaves a form to fill in from the page; `null` means "not known" and is not shown.
- What GitHub does not say, and is the film: what annoyed whoever made it, how it does its trick, where it fails. README, then the code of the trick, then the issues with most comments.
- **Run it if you can**, somewhere of its own and never as root with your credentials: it is code of strangers. What the terminal shows is what you typed and what it answered, trimmed and never invented. If you could not run it, take it from its documentation and say so in research.md.
- A star is interest, not quality, and it can be bought. "20 000 estrellas" is a fact; "el mejor" is not.
- **No licence means that nobody has permission to reuse it.** Not "open source", even if the code is in sight. "Free" is said only if nothing has to be paid to do what the film shows (an API with a price is not free).
- Before the render, `repo --project <slug>` again: the figures age.

## 3. The map, in beats.md
32 s, 120 bpm, 64 beats.
| Beats | What is seen | What is heard |
|---|---|---|
| 0..8 | **by hand**: somebody suffers the annoyance, one gesture per beat; at 5 it goes wrong. The question is on frame 0 | minor, behind a filter; a clack per gesture |
| 8..16 | **the find**: the box lands at 8, opens at 10, and the card of the repository comes out; its labels on 12, 13 and 14 | boom; the filter opens, major |
| 16..24 | **it works**: what one types, and what it answers | ticks, clack of enter, bell |
| 24..29 | **what comes out**, large: the real result | boom and coin |
| 29..44 | **how**: ONE thing on a belt, and three machines that change it, on 31, 35 and 39 | servo, clank; the band stops at 42 |
| 44..52 | **the figures**, with their date: the one that says most, counted up to 47 | ticks that climb, thump |
| 52..60 | **for whom, and its limit**: two that say yes and one that says no | bells; wrong |
| 60..64 | the first scene has already begun; the question opens at 61 | the first bar |

Choose for your story: who suffers it (age, clothes, place), the gesture of each beat, what goes wrong at 5, the three machines, the figure, the limit. Move the limits of the parts if the story asks; keep 0, 8, 24 and the loop.
| What it is | By hand, 0..8 | The thing on the belt |
|---|---|---|
| it saves work (converts, downloads, orders) | papers, files or clips moved one by one; the pile falls | the disordered pile → sorted → one file |
| an AI on your own machine | a letter goes out of the window with your secrets | the question → pieces → the answer, inside the same house |
| a library for programmers | bricks made by hand, crooked | brick → wall → house |
| security, privacy | an open door, eyes behind the window | the message → locked box → only the friend opens it |
| a game, an emulator | an old cartridge that no console reads | cartridge → data → the game in the phone |

## 4. Say it for who does not know
- The name of the repository, once, large, on the card; and its line `says=` tells **what it does in five words that a child knows**: "Videos verticales con código", not "Programmatic motion engine".
- Repo, commit, fork, framework, API, LLM: out of the signs, or drawn. "Cambios guardados", not "commits".
- A machine has ONE word, a verb or a thing: GUION, DIBUJO, MÚSICA. If a step cannot be drawn as a change of the thing, it is not a step: join it to the next one.
- The signs: a verb each, five words or fewer. A balloon for a feeling ("¡Otra vez no!") or for the doubt: `v.say(a, b, text, "ana")`, and its place comes alone.
- The limit is a real one: no licence, only on Linux, it needs a graphics card, it was abandoned (`archived`), it is five days old. An advert would hide it; that is why they believe the rest.
- Do not copy the logo of a company, and do not show its app as if it were yours: draw what the thing does.

## 5. The pieces
In look.py they are already `look.<piece>`; in another video, `from vectorframes.repo_pieces import ...`. Times are seconds of the scene, `s.at(beat)`.
```python
REPO = github.load(HERE)                                                          # repo.json
look.repo_card("rc", REPO, a(10), says="Tu propia IA en casa", chips=[a(12), a(13), a(14)], x=540, y=775)      # stars, language and licence, each if it is known
look.terminal("tm", [("", "$ ollama run llama3"), ("ok", "...")], w=840, times=[...], cps=44)                  # "$ " and "> " are typed; the rest appears
look.belt("bt", [("GUION", a(31)), ("DIBUJO", a(35))], [before, after_one, after_two], y=1330)                 # one stage more than steps, each drawn with its base at (0, 0), 440 x 420
look.count_up("cu", REPO["stars"], a(45), a(47), x=540, y=705, size=200)
look.chip("c", "gratis", a(13), x=540, y=900);  look.editor("ed", [seconds of each clip], broken=a(5), x=540, y=735)
look.card("c0", icon, "USAS UNA IA", a(54), ok=True, x=250, y=700)                                             # ok=False crosses it out
phone("p", 560, screen=[...]);  browser("b", "github.com/...", [...]);  tree(...);  code(...)                   # vectorframes.technical
```
- The result of 24..29 is the REAL one if it can be seen: a capture or an image made with the program, in `assets/`, inside `phone(...)` or `window(...)`.
- `REPO["stars"]` may be 0 and any figure `null`. Choose the one that surprises: stars in how many days, commits in a week, one single person behind something that millions use.
- Heads stay under the card, the cards and the terminal: y 498..1010 are theirs, a person at a desk begins at y 830 with size 1.5, and a standing one of size 1.0 at y 1150.
- **The song** (`vf-composing`): `byhand` in minor, `FOUND` in major from bar 2, and `sweep` opens at 8. Write another tune: `TUNE`, root and chords.
- **The loop** is ONE shot seen from two places: `looped(s, 60, by_hand)` at 0 and at 60. On beat 64 the hand is in the middle of a gesture.

## 6. A list of several
"Recomiéndame 5 repositorios": three to five, no more, all of ONE need ("para aprender a programar", "para no pagar Photoshop").
```bash
python -m vectorframes repo one/a two/b three/c --project <slug>          # github.everyone(HERE) returns them all, in that order
```
| Beats | What is seen |
|---|---|
| 0..8 | the need, by hand; the question says how many: "¿AÚN PAGAS POR ESTO?" |
| 8..56 | one part per repository, of 8 beats for five, 12 for four, 16 for three: its box lands on the first beat, its card, and ONE action that is what it does. A mark `1/5` in the same corner, since what is counted is watched to the end |
| 56..60 | all the cards together: that is the frame that people save |
| 60..64 | the first scene again |

Each one with its own colour, its own place and its own action: five equal parts with other names are a table, not a film. The strongest is the last, the second strongest the first. All were opened and checked; one without a licence or abandoned says so or does not enter.

## 7. Look, review, deliver
`check`, `boards` (open every sheet), `critique <slug> pulse`, `render`, `rhythm`. Besides the questions of the review:
- Cover the signs: is it still understood what annoyed them and what the program does?
- Ask what it is to somebody who has never programmed: do they answer with a verb ("te hace los videos") or with a noun ("es una librería")?
- Is each figure the one of repo.json, with its date on screen? Did what the terminal shows really happen?
- Could the owner of the repository complain that something is not true? Could a user of it complain that the limit was hidden?
- `rhythm` says "closes on itself", 32.00 s and a tempo of 120. Nobody has listened to it: say so.

Weak: a character points at a screen while signs list features. Strong: the pile falls on her at 5, and at 31 the same pile comes out of a machine as one file.
