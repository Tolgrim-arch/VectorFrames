---
name: vecinos
aliases: neighbours, neighbors, vecino
people: only when the user names it
description: Painted neighbours. People with big heads, expressive eyes and bodies of every kind, brushed in gouache with ragged edges, in a quiet, warm street or room. For stories where somebody lives what is told.
---

# Style: Vecinos

What the user means by "use the style Vecinos". They approved it piece by piece, so what follows is decided. The story, the staging, the places and the visual idea are still yours, and different in every video.

## What never changes
- **People tell it.** `Painted` people (`person()` in look.py) with a big head and thin limbs. Feelings are read in the face from far away: 30 of them, by name.
- **Nobody looks like anybody else.** Another body, skull, eyes, nose, mouth and hair for each one, before another colour of shirt. The outline alone has to tell them apart. Say `body` and `face=Face(...)` once in look.py and reuse them.
- **Gouache on what lives**: the people, and what they touch or what matters (`paint()`). Ragged brush edge, planes of shade, no outlines around bodies.
- **The world is clean and paler**: flat shapes with one plane of shade, hazed towards the air, without texture. That difference is what makes the people come forward.
- **Colours of a warm evening**: muted earth, brick, mustard, teal, on cream air. No pure black or white, no neon. One saturated colour per scene, for what the eye must reach.
- **One light**, from above left. A contact shadow under whoever stands.
- **Hands are one flat silhouette**, without drawn fingers.

## The bodies, as the user corrected them
- A woman is told by her outline, never by lines drawn on the chest: the curve of the bust, a straight waist, the curve of the hips. Clothes follow it and end at the waist, so the hips are seen.
- Her legs are round: thigh, knee, calf. `woman_curvy` is an hourglass with thick legs; `woman_big` has much wider hips and legs, and a marked bust. A bust is a wide round curve, never a peak. A man has straighter sides and legs.
- Short sleeves are short and cover the arm whole, with a little cloth to spare: no skin beside them, no armour.
- Hair is two pieces, `hair=` and `fringe=`. Give each person of a cast another pair.
- These are adults in everyday clothes and ordinary poses. For a child or a schoolgirl use a straight `Body(..., bust=0, curve=0)`, smaller.

## The face, as the user corrected it
The pieces do this by themselves. Do the same if you draw one by hand.
- The black contour of the eye always stays. The eyelid moves inside it as flat colour, darker and warmer than the skin, with no line of its own.
- Lashes start under the eye. `joined` eyes have no contour.
- Painted lips are only for women; open mouths end thin at the corners.
- Round blush is generous (`blush_style="circles"`).

## What each video decides
- **The visual idea**, from its topic (`vf-art-direction`). The style is how it is painted, not what is seen: a data leak can be a neighbour reading somebody else's letters.
- **The cast**: two or three people with a role. A company or a repository can be a person, a shop or a house of the street.
- **The place**: `street()` and `room()` are a beginning. Draw the place of this story with the same rules: a server room, an office, a market.
- **The palette**, moved towards the story: colder for a loss, one brick red for the conflict. Write it in art.md and in look.py.
- Real logos and interfaces stay exact, on a painted object: a sign, a screen, a parcel (`load_svg`).

## Staging in 1080 x 1920
- Two people standing: size 1.2 to 1.3, feet at `FLOOR`, about 440 px between them, title from y 300 to 450. Captions stay where the tool puts them, over the legs: lower, the apps cover them (`python -m vectorframes safe <slug>`). One who tells or suffers: size 2 or more, cut at the waist, face in the upper half. A close-up of a face: size 4.
- Let one face lead. The others look at it, or at the thing.
- Change the feeling exactly on the word that causes it: `.feel("neutral").feel("furious", at=s.T("word"))`. A still face before it makes it stronger.
- Movement is small and has a cause: a glance, then the head, then the hand. The brush does not tremble unless you want it to (`Finish("gouache", boil=3)`).

- They can walk in, run, sit, jump and dance (`.walk`, `.sit`, `.jump`, `.dance`). Use it when the story moves; a person who only listens stands still.

## Wrong for this style
Clean vector people, gradients on skin, texture on everything, five smiling people in a row in every scene, dark backgrounds with neon, stock icons floating next to a head.

## Pieces
`python -m vectorframes read vf-illustration toolkit` has every option of `Painted`, `Face`, bodies, feelings, poses and finishes. Complete pictures: `examples/illustrations/neighbours.py` and `night_market.py`.
