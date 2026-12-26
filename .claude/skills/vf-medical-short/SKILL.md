---
name: vf-medical-short
description: Makes a WHOLE medical short like the one of the snakebite (corto médico, short médico, "qué pasa en tu cuerpo si...") - 32 seconds without a voice, on the beat of the music, in a perfect loop - somebody drawn in the style vector-irasutoya has an accident, the camera dives into the body in pixels, the harm is seen working, the body or a medicine cures it, and the first scene begins again. Use whenever the user wants to recreate that video or asks for a short about a wound, a cut, a burn, a haemorrhage, a bite, a sting, an infection, a disease, a medicine, a vaccine or how something heals. It gives the commands, the map of the 64 beats, a film that already works to begin from, the music, the camera, the medical sources and the review. The pieces alone (cells, vessels, a snake in another video) are in vf-body.
---

# A medical short, whole

What the user approved: `projects/mordedura-serpiente` ("el video de mordedura es excelente"). Same kind of film, another story: never the same scenes with other words.

## 1. Begin
```bash
python -m vectorframes new corte-dedo --language es --request "haz un short médico de cómo se cierra un corte en el dedo"
python -m vectorframes status corte-dedo          # after every step: it says what is next
```
It prints `Recipe: medical short`. If it does not, because the words were others: `--style vector-irasutoya,pixelbeat --format pulse --request "short médico: <their words>"`. If they ask for a voice, this is not the recipe: `vf-video-workflow`, with the pieces of `vf-body`.

**video.py is already a whole film**: a scraped knee, with its song, its dive, its wound that opens and closes, its cards and its loop. Look at it before you write (`preview <slug> --beats 0 3 7.5 12 22 28 33 42 50 58 62`). Then tell your story with it, part by part, and delete its line `# STARTER:` when nothing of the knee is left. It is there to show how the parts are joined, not to be recoloured.

## 2. Facts first (`vf-research`)
- World Health Organization, a national health service, reviews in PubMed Central. Six facts or more: what breaks, what it was for, why it does not stop by itself, what cures it, what the body repairs, what to do. Every claim of a sign is in research.md.
- Look for **the oddest true thing**: the venom does not burst the vessel, it cuts the net that held it. That is the centre of the film (beats 16..26).
- **Say which one it is**: a viper breaks vessels, a cobra acts on nerves. "Este veneno", never "el veneno".
- What cures and what repairs are different: an antivenom stops the venom, the body rebuilds. Never promise that damage is undone, nor give days or a dose that the source does not give.
- What the drawing simplifies (sizes, times, two proteins with one face) is written in research.md under "Disputed or unknown".
- First aid from the WHO or a health service only. If a source does not mention something, do not say it.
- Blood, not gore: cells, never the open flesh of a person. No real patient. A subject such as self-harm, suicide or an overdose is not for this format.

## 3. The map, in beats.md
32 s, 120 bpm, 64 beats: measured in the references of the user, where 80 % of the cuts fall on a beat.
| Beats | What is seen | What is heard |
|---|---|---|
| 0..8 | **the accident**, sharp, with somebody. The question is on frame 0; the blow on 2; the camera has found the wound by 6 | the band; a boom on the blow |
| 8 | the dive ARRIVES | whoosh into it; the filter shuts |
| 8..32 | **the harm** in 3 or 4 steps of 4 to 8 beats, one verb each: what holds it, what breaks it, what escapes, why it does not stop | one sound per action, closer and closer |
| 30..32 | the breath: nothing new, two heartbeats | pad and heart only |
| 32..38 | **outside again**: the test, the treatment, the hands that help | the filter opens; a bell per drop |
| 38..54 | **the cure**: the places of the harm, the other way round. Something is counted (3/8) and goes twice as fast at the end | major; a bell that climbs the scale with each one |
| 54..60 | **what to do**, one line and three cards | a clack for each |
| 60..64 | the first scene has already begun; the question opens at 62 | the first bar of the song |

Choose for your story: who (age, clothes, place), the blow of beat 2, the three verbs of the harm, what is counted in the cure, the three cards. Move the limits if the story asks, and keep 0, 2, 8, 30, 32 and the loop.
| Subject | Harm | Cure |
|---|---|---|
| a cut or a graze | `skin(wound=)`, `red` that climbs out | `platelet`, `fibrin`, `white`, the wound to 0 |
| a bruise | `Vessel(gap=)`, `spill`, `tissue(hurt=)` without a wound | the gap closes, `white` cleans |
| an infected wound | `germ` that divide on each beat | `white`, `antibody`; the antibiotic as `drop` |
| a vaccine | a `germ` that is asleep | `antibody` that learn its shape; the real one arrives and lasts one beat |
| a sting or a bite | `skin(holes=)`, `drop`, `toxin` | `antibody` |

An organ or a cell that does not exist is made with `blob`, `rope` and `face` in `vectorframes/pulse/body.py`, for every video, not inside this one.

## 4. Say what everything is
The user, on the first knee: "solo un tipo que sabe de biología lo entendería, mientras que alguien como yo solo ve bolitas interactuando entre sí". **Whoever watches has never heard of a platelet.** Every kind of thing gets a white dot, a line and its name when it appears; `check` refuses a piece that nobody names.
```python
v.name(10.75, 15.5, "red")                                          # GLÓBULO ROJO / lleva el oxígeno. It follows the cell and finds the place of its card
v.name(16.5, 20.5, "platelet:0", note="tapa las heridas")           # that one: draw it with who=0. The one that lives longest and moves least
v.name(50.25, 53.9, "skin:new", "PIEL NUEVA", note="cerró la herida")   # your own: view.mark("skin", x, y, r, "new") where you draw it
v.say(21, 23.8, "¡De aquí no pasas!", "platelet:4")                 # what they say gives the context
```
- The name, and under it **what it does in four words that a child knows**: "hilos que sujetan", not "proteína fibrosa". Nothing in the picture is assumed to be known: neither the colour nor the face says it.
- One or two names at once, each open two seconds, one after another and not all on the same beat. Name the thing before it acts.
- A balloon for a feeling or an intention ("¡Oh, no!", "Si se hincha, ve al médico"), five words or fewer, three to five in the film. `v.say(a, b, text, "doc")`, with the id of who speaks: the place comes alone.
- Both films do it: `projects/mordedura-serpiente` names thirteen things, one after another, each with the beat on which it acts.

## 5. Draw it
Read `vf-body` for the pieces and `vf-pulse` for events and signs. What the starter solves:
- **The song** (`vf-composing`): `harm` in minor, `CURE` in major from bar 9 or 10, and `sweep` shuts at 8 and opens with the cure. Write another tune: `TUNE`, root and chords.
- **Harm and cure are one number**, so nothing stays half broken: `healed(17, 48)` breaks on 17 and is whole on 48; a `track` that goes down one step per beat closes a wound.
- **Everything arrives on its beat**: `arrive(since, start, end)` for what flies, `squash(since)` for what is hit, `v.glow("catch", t)` for the light.
- **The camera** is the table `KEYS` (beat, (zoom, height)): it changes on the beats of the story, never drifts without a reason, and leaves calm under the sign (blood, tissue; not cells or gold threads). In the breath it is still.
- **The dive**: `dive(..., s.at(8), x=, y=)` on the wound in px, and a `push` towards the same point before it. `back=True` comes out.
- **Outside**: `look.who`, `look.card(id, "wash", "LAVA", at, ok=True)` (icons tie cut suck wash dry cover, or your own; ok=False crosses it out), `look.plaster`, `look.drip`, `look.splash`. If what people believe is dangerous, show it crossed out.
- **Places that do not move go in `still(...)`**: without it the export takes an hour, with it about ten minutes.
- **Faces tell it without words**: a red cell in fear, a platelet that smiles when it lands.
- **Signs**: `bare=True`, two lines, a verb, five words or fewer; the figure or the doubt goes in `note`.

**The loop** is not a cut that looks alike: it is ONE shot seen from two places.
```python
def accident(at, dur): ...                                     # at(2): the blow; at(-4): beat 60, when they enter
@v.scene(0, 8)
def begins(s): return [dive("dv", looped(s, 60, accident), [s.pixels("in", inside)], s.at(8), x=..., y=...)]
@v.scene(60, 64)
def again(s): return looped(s, 60, accident)
```
On beat 64 they have to be in the middle of a step. The sign of the question crosses too: `v.sign(62, 64 + 4.75, ...)`.

## 6. Look, review, deliver
`check`, `boards` (open every sheet), `critique <slug> pulse`, `render`, `rhythm`. Besides the questions of the review:
- Point at each thing with a finger, on any beat: can somebody who left school at twelve say what it is and what it is doing?
- Cover the signs: are the harm and the cure understood? Is it clear on beat 5 WHERE it hurts?
- Is the wound in the same place of the body on beats 5, 7 and 33, and does the lens open exactly on it?
- Is anything of the harm still there on beat 53 (a loose cell, an open row of skin)?
- `rhythm` says "closes on itself", 32.00 s and a tempo of 120.
- Nobody has listened to it: say so.

Weak: the character looks at the camera while signs explain a wound. Strong: a cell squeezes out of the hole on every half beat, each one a step higher, and on the next beat something smiling sits on the hole.
