---
name: vf-characters
description: Contains the people of the style vector-irasutoya (Elenco Irasutoya), ready to use and all different - 21 by their role (jefe gordo, calvo y malhumorado, gerente, ejecutiva, oficinista, empleado, guardaespaldas, musculoso, chicas, gamer, mamá, papá, embarazada, abuela, abuelo, niña, niño, bebé...) and the pieces to make anybody else (10 bodies, 10 heads, 12 eyes, six ages from baby to elder) who act with the whole body in 50 poses (they jump, shrink, lean, kneel) and are drawn from every side: three quarters, profile and back, so that two who talk look at each other. They move alive (impulse, hair and clothes that arrive later) and explain with graphics - they look, point and the card enters. Use whenever a video in vector-irasutoya has a person in it, for business, money, family, parenting, health or school, and whenever a character has to be fat, muscular, old, a child or simply not look like the last one.
---

# The cast: nobody looks like anybody

In `vector-irasutoya` people share a language (flat colour, coral cheeks, chalk edge, ball hands), **never the head and the body**. The user said it: "todos comparten la misma cabeza y el mismo cuerpo" was the worst fault of the style. Two people in a video differ in the outline of the body, in the head and in the eyes; hair and clothes come after.

## 1. Is it one of the ready ones?
```python
boss = cast("jefe", 735, turn=-0.3).feel("enraged", at=2.3).pose("hips", at=2.3)      # look.py of the style
boss = saved("jefe", x=735, y=1500, size=1.5)                                          # anywhere: from vectorframes.irasuto_cast import saved
rival = cast("jefe", 300, id="rival", hair="combover", top_color="#6b5a4a")            # any argument changes them; id= if it is twice on the screen
```
Pictures: `styles/vector-irasutoya/images/roles.jpg`. Names in Spanish or English, with or without accents:
- **Work and money**: `boss` (jefe: fat, thick, bald, always cross), `manager` (gerente: fat, comb-over, braces), `executive` (ejecutiva, jefa), `office_woman` (oficinista), `employee` (empleado: thin, tired), `bodyguard` (guardaespaldas).
- **Anybody**: `strongman` (musculoso), `cool_girl` (chica), `sweet_girl` (chica dulce), `curvy_woman` (mujer curvy), `gamer` (jugador), `teenager` (adolescente).
- **Family**: `mother` (mamá), `father` (papá), `pregnant` (embarazada), `grandmother` (abuela), `grandfather` (abuelo), `girl` (niña), `boy` (niño), `toddler` (it walks), `baby` (bebé, sitting on the floor; `on_floor=False` stands).

They always look the same, so they can return in a series. The character whom the user saved, Makima, is called in the same way.

## 2. If not, make one
`person(id, x, ...)` of look.py chooses from the id whatever you do not say (`vary=True`), so two people are never copies. For who matters, decide it. Say `woman=True` or `False`: a name does not tell it. The same person keeps the same `id` in every scene; with another id, say all their pieces.
```python
judge = person("judge", 540, woman=False, age="elder", figure="heavy", face="square", eyes="narrow", brows="bushy", nose="long", marks=("wrinkles", "bags"), hair="receding", top="coat", top_color="#2f3238", mood="serious")
```
| Piece | Values (see `images/figures.jpg` and `images/features.jpg`) |
|---|---|
| `figure` | classic slim feminine curvy pregnant heavy sturdy muscular bony stout. Every garment follows it, and the hands still reach what they touch |
| `age` | adult teen child toddler baby elder. It brings the head, the size beside an adult, the eyes, the wrinkles and the bent back. A minor keeps the body of their age, always dressed |
| `face` | classic round oval heart slim square pear gaunt. For girls: heart, oval, slim. Heavy men: pear, square |
| `eyes` | dot bead tall round lashes iris (with `eye_color`) almond droopy sharp narrow sleepy smiling |
| `brows`, `nose` | thin flat arched short tiny thick bushy none; dot triangle button long round big |
| `marks` | several: wrinkles smile_lines bags jowls stubble freckles mole scar shine (a bald head) |
| `hair` | also for whom it leaves: bald none receding slick combover perm, and curl (a baby) |
| `extras` | also sunglasses apron suspenders necklace flower hairband bib pacifier |
| `top` | also tank and onesie |
| `mood` | how they are when nobody says a feeling: `mood="cross"` is a bad temper without signs; also sly, serious, happy, sad |
| `stoop` | 0 to 1, the bent back; it is seen with a `turn`, which it brings |

- **Eyes have no white glint**, not even those of babies or `iris`: the user wants it only when the feeling is of shining eyes (`dazzled moved hungry pleading`). Ears are behind the head, so that the cheeks stay whole.
- **One trait rules** (the belly, the jaw, the neck, the eyes) and the rest is quiet. Kind: round, droopy, short brows. Hard: square or pear, sharp or narrow, thick brows. Tired: gaunt, sleepy, bags.
- A body is not a joke nor a verdict: a fat person is also the doctor, a boss can be slim. Give the bad temper to `mood`, not to the weight.
- Never the likeness of a real person: draw the role.

## 3. What they do
All of `Irasuto`: `.feel .pose .present .point_at .look_at .move .facing .gaze .talk .walk .sit .jump .dance .hold .eat .fit`.

**The whole body acts** (`images/poses.jpg`). `.pose("cheer", at=2)` is not two arms: they jump again and again. The 50 poses bring the legs, the hip, the back and the head, and go from one to the next with a step:
- they leave the floor: cheer banzai punch startled. They take less room: shy cheeks cover despair sulk (squatting) pray bow. They go towards something: point invite grab scold; or back: wave stop peace.
- With the arms at rest, the feeling moves the body alone: `feel("sad")` sinks the shoulders. Heavy and old people jump less.
- `body=` changes it: `pose("explain", body="shy")`, or `body="rest"` for the arms alone. **Behind a desk or cut at the waist say `acting=0.2`** when you make the person (`acting=0`: only the arms), or who shrinks hides the face behind the laptop.
- A jump takes 100 px at size 1 of air over the head, and `point` 60 px to its side: leave them.

**From which side** (`images/turns.jpg`). **Two people who talk look at each other, never both at the camera**: the user rejected it.
```python
ana.talk(1, 3, to=leo); leo.talk(3, 5, to=ana)       # a conversation: nothing else is needed, both turn (three quarters, the calm way)
boss.facing(leo, profile=True, mutual=True)          # a dispute: both wholly from the side, in one line
leo.facing("back", at=4, until=6)                    # they turn away, and back again
leo.facing("front", at=8)                            # now to us
```
- Names: front left right (three quarters) profile_left profile_right back, of the screen; "perfil", "de espaldas", "3/4" or "side" are understood too. Or who or what they look at: a person, an animal, an element, an x. Also when you make them: `facing=ana`. If that one walks past, they follow with the eyes. `dog.facing(ana)` works for animals and birds.
- `preview`, `draw` and `gif` warn when two people talk and both look at the camera. A person can only be looked at if they are already made: `ana`, `leo`, and then the orders.
- What it is for: three quarters by default when there are two or a thing to look at; profile to face somebody, queue, push; back to leave, to look at a screen or at what we look at. In profile a face says half: for the strong feeling, turn them to us in that beat.
- Who looks to the left points, waves and walks to the left; what they hold can still be read. `anchor()` follows the turn. Who eats is always seen from the front. Animals that stand and robots turn the body, and the head only to three quarters.
- `turn=` from -0.4 to 0.4 is only a little life in a front view; from 0.45 on it is already three quarters.
- **A hand on a point of this body**: `ana.reach(40, -90, "fist")` (x outwards from the axis, y from the waist, up is negative), inside `.pose((left, right))`. The function `reach()` of look.py only measures the classic body.
- **For families**: `mum.hold(swaddle("newborn", 180))` a newborn in both arms (`awake=True`), `hold(bottle("b"))`, for a baby `hold(bottle("b", 58), to="mouth")`. **For who is old**: `hold(cane("c"))`, whose foot finds the floor.
- `size` is that of an adult: a baby with the same `size` is as small as it is. Do not make it smaller again. In a place in 3D, `place.stand(baby, x, z)` without `tall=`.
- `on_floor=True` sits on the floor facing us and cannot walk, jump or eat.
- A wide body needs room: 330 px at size 1 for the boss, 220 for others. Behind a desk, the person first and then the desk.
- Heads of children are wide: they stand in front and lower, or at 260 px from the next one.

## 4. You say what happens; they act it
Nobody plans the movement. A whole scene of somebody who explains is this, without a pose, a position or a second to adjust:
```python
ana = cast("ejecutiva", 540).talk(0.3, 7.5).feel("surprised", at=s.T("gratis"))
stars = ana.present(card("stars", "12 000"), at=s.T("estrellas"))       # drawn around (0, 0), without x or y. Put this RESULT in the scene
price = ana.present(card("price", "0 €"), at=s.T("precio"))
return [ana.element(s.duration), stars, price]                          # card(): a Group of yours, a chart, a Text, a prop
```
What comes alone: who talks moves the hands, by their mood; a feeling that arrives (`at=`) brings its gesture; a card gets its place (under the headline and out of the buttons of TikTok), its size and its entrance, the eyes and the arm go to it, the arm comes down, the next one goes to another free side, and without one it replaces the first; when two talk, it goes over them; a hand that holds a thing keeps it. Before a gesture there is an impulse (`at` is still the word), and hair and clothes arrive later.

**A balloon**: `line = ana.say("¿Me sube el sueldo?", at=1, to=boss)`, and `line` in the scene. Its place, lines, tail, time to be read and the mouth come alone; two at once do not cover each other. On the beat: `v.say(a, b, text, "ana")`.

**Only to change it**:
- `.pose(...)` always wins over what comes alone; `.pose("rest")` leaves the arms free again. `life=0.5` is calmer, 1.4 a cartoon, 0 stiff and without gestures of its own.
- `present(..., until=6, enter="slam", accent="tada", mark="circle", pose="point")`: names of `vf-motion-fx`. With an `x` or a `y` of yours, the card stays there. `frame=(W, H)` if the picture is not 1080 x 1920.
- `ana.point_at(card, at=4)` for what is already there, `ana.look_at(leo, at=5, until=6)` for the eyes alone: an element, a person, (x, y).
- `ana.move(hop(at=7), headbop(bpm=112))`: movements of `vectorframes.moves` made by the person. Not `animate(ana.element(D), ...)`: the hair would not notice.
- `preview` (and `check` in a video on the beat) warns of a card that is not in the scene, is cut or covers a face, and of a balloon on a face.

Moving: `examples/gifs/irasutoya_solo.py` (start here: only what happens is written), `irasutoya_charla.py` (a conversation in balloons), `irasutoya_explica.py` (cards with movement of their own), `irasutoya_jefe.py` and `irasutoya_familia.py` (every age).

## Before you go on
Look at the whole cast in one picture (`draw`, or `preview`): fill it black in your head. Is it clear who is who? If two could swap clothes and nobody would notice, change the body or the head of one.

A character that will return in other videos: a row of `ROLES` and `ALIASES` in `vectorframes/irasuto_cast.py`, its name in this file, and `python styles/vector-irasutoya/images.py roles`. A new body, head or eye: a row of `vectorframes/irasuto_figures.py`; how the body goes in a pose, a row of `ACTS` in `irasuto_acting.py`; a piece from the side, `irasuto_views.py`; how a hair or a garment swings, a row of `irasuto_life.py` (then `images.py poses turns`); the pictures `figures` and `features` show it by themselves.
