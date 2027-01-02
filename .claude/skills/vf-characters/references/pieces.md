# Every piece of a person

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
| `extras` | also sunglasses apron suspenders necklace flower hairband bib pacifier goatee; headset mask stethoscope badge vest; chef_hat police_cap hard_hat fire_helmet grad_cap straw_hat hood |
| `top` | also tank onesie scrubs uniform chef robe (`images/wardrobe.jpg`) |
| `pattern`, `emblem`, `shoes` | stripes pinstripes dots checks stars (`pattern_color`); star heart bolt code or a word of 6 letters; sneakers boots |
| `colors` | of each extra: `{"cap": "#3f7fc4"}`; the others take `accent` |
| `exaggerate`, `drawn` | for a caricature |
| `mood` | how they are when nobody says a feeling: `mood="cross"` is a bad temper without signs; also sly, serious, happy, sad |
| `stoop` | 0 to 1, the bent back; it is seen with a `turn`, which it brings |

- **Eyes have no white glint**, not even those of babies or `iris`: the user wants it only when the feeling is of shining eyes (`dazzled moved hungry pleading`). Ears are behind the head, so that the cheeks stay whole.
- **One trait rules** (the belly, the jaw, the neck, the eyes) and the rest is quiet. Kind: round, droopy, short brows. Hard: square or pear, sharp or narrow, thick brows. Tired: gaunt, sleepy, bags.
- A body is not a joke nor a verdict: a fat person is also the doctor, a boss can be slim. Give the bad temper to `mood`, not to the weight.
