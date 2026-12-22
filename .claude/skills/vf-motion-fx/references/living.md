# Movimientos Vivos: movements ready for anything

`animate(e, *moves, blur=0, box=None)` returns a group that you put in the scene instead of `e`. `e` can be a word, a card, a character, a `Picture`, a `Shader` or another animated thing. The first move is the innermost: entrances first, loops after.

```python
from vectorframes import animate
from vectorframes.moves import headbop, leave, pop, punch, slam, wiggle

title = animate(title, slam(at=s.T("gratis")), leave(at=3.2, side="left"), blur=0.6)     # blur: trail of a real camera when it goes fast
hero  = animate(hero, pop(at=0.3), headbop(bpm=112))
for i, (card, t) in enumerate(zip(cards, spread(5, 1.0, 0.5))):
    scene.add(animate(card, drop(at=t), wiggle(amount=0.4, seed=i)))                      # another seed for each, or they dance together
```
Names, meaning and arguments: `python -m vectorframes moves entrances` (also `exits`, `loops`, `accents`, or one name).

| | |
|---|---|
| Entrances | `pop slam drop swoosh spin_in unfold stretch_in roll_in flip_in glitch_in appear` |
| Exits | `leave shrink topple sucked vanish` |
| Loops | `headbop bounce heartbeat wiggle jitter rattle breathe float_ swing rock spin orbit sway ripple scribble hover3d` |
| Accents | `punch tada rubber jello nope hop hit shake tug whirl spin3d blink flash` |

## Which one
- **Weight**: heavy → `slam`, `drop`, `topple`; light → `float_`, `swoosh`; rubber → `rubber`, `jello`; paper → `jitter`, `unfold`; living → `breathe`, `headbop`, `sway`.
- **Emotion**: joy `hop` `tada`; love, urgency `heartbeat`; doubt `nope` `rock`; fear `rattle`; anger `shake` `slam`; mystery `appear` `hover3d`; failure `glitch_in` `topple`.
- **To the music**: `headbop`, `bounce` and `heartbeat` take `bpm` and `offset`, or `beats=[...]`, the seconds of a real song.

## Details that matter
- `slam(at)` and `hit(at)`: `at` is the blow. `drop(at, dur)`: it touches the ground at `at + dur`. `hop(at, dur)`: it lands at 70 % of `dur`. Put the word and the sound there.
- Loops start and stop smoothly with `at` and `until`. A loop during a long text: `until=` the moment when it has to be read.
- The pivot comes from the box of the thing (its base for `drop`, its top for `swing`). If a shadow or a halo makes the box too large, give `box=(x0, y0, x1, y1)`.
- Some moves bend the outline (`jello rubber sway ripple whirl tug hop flip_in hover3d`): they cost more. For a big scene or a photograph prefer the rigid ones.
- Letters one by one: a `Group` in the place of each letter, with `animate(letter, drop(at=0.1 + 0.07 * i), hop(at=2 + 0.07 * i))` inside. With `SplitText` (`vf-video-build/references/kit.md`) the pieces are already in their place.

## A chain that always works
Prepare (0.15 s, the rest stops) → blow (`slam`) → consequence (`shake` of what is near, `dust`, `flash`) → rest (0.5 s, only `breathe`) → answer to its word (`punch`) → exit pushed by what enters (`leave`, with the next `swoosh` from the same side).

*Traps*: `punch` on every word; three loops at once in the same thing; `wiggle` on text of more than four words; everything entering with `pop`.
