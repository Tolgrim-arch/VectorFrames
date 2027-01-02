# A known person: the caricature

The user decided it: when a video speaks of somebody known, the viewer has to recognise them without reading the name. A streamer with a generic face in the place of a real streamer was a fault.

## 1. Are they known, and how do they look?
- Look for them: official profile, an interview, their channel. Look at **three pictures or more, of the time of the story** (people change their hair). No tool to see pictures: look for written descriptions, and say in your delivery that the likeness was not checked.
- **No picture of their face exists, or they hide it**: `cast("desconocido")` or `character "un programador desconocido"`. Never invent a face. If they use a mask or an avatar in public, draw that.
- A private person, a minor, a victim: `unknown` too, although their photograph can be found.

Write in research.md, with the source: **five to seven traits, from the strongest to the weakest**. What would a friend draw in ten seconds? Hair (outline, parting, colour) tells the most; then the shape of the head, facial hair or glasses, the clothes they always wear, the body, the usual expression, and last the eyes and the nose.

## 2. Build it
```
python -m vectorframes character "hombre flaco de piel clara, pelo largo castaño despeinado, barba corta, cejas gruesas, sudadera negra y auriculares" \\
    --set exaggerate.nose=1.3 --set exaggerate.long=1.08 --like foto1.jpg foto2.jpg --save "Su Nombre"
```
`--like` puts the character beside the photographs (`build/`, never committed). Say skin, hair and body always: what you do not say is invented. Change one thing at a time, the strongest trait first:

1. **The hair**: `hair`, or `fringe` + `back` + `dome` + `locks` (`images/hair_pieces.jpg`).
2. **The head**: `face`, and `exaggerate`: `long forehead cheeks jaw chin` (1 is as it was; 1.1 to 1.3 is seen, over 1.5 breaks).
3. **The face**: `eyes brows nose marks`, and `exaggerate`: `eyes gap brows nose mouth`. Two traits taken far and the rest quiet; if all is large, nothing is.
4. **The clothes** they always wear: `top pattern emblem extras colors`. `emblem="LIVE"` writes a word of 6 letters at most.
5. **What no table has** (a lock, a strange hat, a scar, a tattoo) is drawn by you, `drawn`:
```python
drawn=({"d": "M-110 -60L-60 -230L-20 -120Z", "fill": "#d9443a", "where": "head", "views": {"profile": "M..."}},)
```
   `where`: head (over the hair), behind (behind the head), chest. Around the middle of the eyes, in a head 240 px wide (crown at y -152, chin at 121); on the chest, the waist is y 0 and the shoulders y -192. `curve`, `tube` and `soft` of vf-illustration give good outlines. Without `views` the front one is narrowed in profile.

Save it in `characters/` and it returns in any video: `cast("Su Nombre", 540)`. If the whole person cannot be told with these pieces (a costume, a robot), draw them whole with `vf-illustration`.

## 3. Is it them?
Open `_like.png`. Cover the clothes: is it still them? Look at the silhouette: does the hair say it alone? If someone who knows them would say another name, go back to the strongest trait. Three rounds are normal. If it does not become recognisable, say so to the user instead of hiding it, and put the name on the screen.

## 4. What a caricature is not
- Draw your own: the photograph is looked at, never traced, embedded or committed.
- Good-natured: exaggerate hair, glasses and gestures, not skin colour, origin, illness, disability or weight.
- They do in the film only what a source says that they did. No invented words in a balloon, no crime, sex, blood or humiliation. What is an accusation stays an accusation (`read vf-research references/disputes.md`).
- Not as if they advertised something.
