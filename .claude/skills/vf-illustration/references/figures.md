# People, hands and animals

**Start from an attitude.** One line of action, a C or an S, runs from the head to the foot that carries the weight. Head, chest and hips are three masses that tilt differently. A body with everything vertical is a mannequin.

**Shape says who it is.** Round: kind, harmless. Square: firm, stubborn, slow. Triangle: quick, dangerous, sharp. Pick one as dominant and repeat it in head, body and hair. The villain is not the hero in black.

**Proportion in heads.** Realistic 7.5; stylised adult 5 to 6; expressive, for a phone screen, 3 to 4; mascot 2. The smaller the figure on the screen, the bigger the head. `Character` is about 3.4 heads: change `head_size`, `legs` and `build` between people.

**Face.** The eyes are at half the height of the skull, one eye apart. The expression is read in this order: brows, eyelids, mouth, tilt of the head. Asymmetry is life: one brow up, half a smile. For an emotion, use only two strong signs, not all of them.
- Where they look is where the viewer looks. Eyes first, head 2 to 4 frames later, body last. Two people who talk look at each other, not at us.
- A smile lifts the lower lid. Fear shows white around the iris. Tiredness is the upper lid, not the mouth.
- Hair is one mass with a direction, in three layers (behind the head, over the skull, fringe) and three or four locks; never lines from the scalp.

**Order of layers.** Hair behind, far arm, far leg, body, neck, near leg, head, features, fringe, near arm, what the hand holds, its fingers. The neck goes into the clothes; the sleeve covers the wrist; the shoe covers the ankle.

**Hands.** One flat silhouette in one colour: no lines between fingers, no nails, no knuckles. The author asked for it, because drawn fingers look deformed. A thumbs-up is a circle with a thumb. Open: a mitten with the thumb apart. Never a single long shape in the middle of a fist, which reads as an insult: whoever points shows index and thumb in an L. Use `hand(...)` instead of drawing one. A giant hand that takes people, words and cards is another thing, with real joints: `BigHand`, in the skill `vf-giant-props`.
A hand that holds: thumb on one side, fingers on the other, and the object between them in the layers.

**Clothes.** Folds start where the cloth is held or bent (armpit, elbow, waist, knee) and die in the loose part. Three or four per garment. Hems and cuffs are curves around a cylinder.

**Animals.** Find first the box of the chest, the box of the hip and the line that joins them; then neck, head, legs, tail.
- Quadruped: what looks like a knee turned backwards in the hind leg is the ankle. The shoulder blade slides under the skin; the belly rises towards the hip. The four feet never form a line.
- Bird: an egg with a direction. The wing is arm, forearm and hand; the long feathers of the hand open. In flight the downstroke is quicker than the rise, and the tips arrive late. The legs leave from the middle of the body, not from the tail.
- Fish and reptiles: one curve from nose to tail; the pattern follows it.
- Dogs, cats, rabbits, foxes, cows, pigs, horses (`vectorframes.irasuto_pets`) and birds (`vectorframes.irasuto_birds`) are ready only in the style vector-irasutoya. Any other animal or style: build it: `curve` for body and head, `tube` for legs, neck and tail, `solid` for the light, each limb in a `Group` whose origin is the joint.

**Eyelids are flat colour.** The skin in a darker, warmer tone, without a line at its edge: it comes down inside the contour of the eye, which always stays. Lashes leave from under the eye, never over it. Open lips are full in the middle and end in nothing at the corners, and only women have them painted; a man has the line of his mouth. The faces do all this by themselves: do it too when you draw one by hand.

**No two with the same face.** Decide each person before drawing: body, skull, eyes, brows, nose, mouth, hair. Two people of a scene differ in at least three pieces of the face and in the outline of the body. The pieces are also character: sharp eyes and wedge brows distrust, droopy eyes and round brows are kind, dots and a wide skull are simple and good. Exaggerate one trait per person (the nose of one, the eyes of another) and keep the rest quiet. The parts of a face are not the culture of someone: vary them inside each origin too.

**Three styles of people, and one by default: `Irasuto`** (vector-irasutoya). The other two only if the user names them (Personajes Geométricos, Vecinos). `Character`: clean, bright, geometric; for technology, explanations and humour. `Painted`: brush edges, muted colours, big eyes; for stories, culture and memory. `Irasuto`: clean Japanese stock drawings with dot eyes and coral cheeks; for friendly explanations and deadpan humour; its bodies, heads and a ready cast (boss, strongman, baby, grandmother...) are in the skill `vf-characters`. One per video: mixed, they look like two borrowed pictures. If a reference picture is given, take its language (proportion, edge, colour), never its characters.

**Test.** Fill it black (`draw --of <id>`). Who is it? What do they feel? What are they doing? If the outline does not answer two of the three, change the pose.

## Makima
A character that the user saved by this name. When they ask for her, draw exactly this one: do not design another, nor change her hair or clothes unless they say so.
```python
makima = cast("Makima", 540).feel("sly").pose("think", at=1.2)      # look.py of vector-irasutoya
makima = saved("Makima", x=540, y=1500, size=1.6)                   # any other video: from vectorframes.irasuto_cast import saved
```
- She is a person of `Irasuto`: `.feel .pose .gaze .talk .walk .sit .jump`, then `.element(seconds)`. Her own faces: `feel("sly")` and `feel("neutral", mouth="flat", blush=-0.3)`. Calm, few gestures.
- `turn=-0.5` or `0.5` looks to one side; the tail goes to the other. `held=`, `size=` as for anybody.
- Seen moving in `examples/gifs/irasutoya_makima.py`. She is a fan drawing of a character of Chainsaw Man, by Tatsuki Fujimoto: never present her as official.
- To save another character: see `vectorframes/irasuto_cast.py`.
