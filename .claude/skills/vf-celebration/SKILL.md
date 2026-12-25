---
name: vf-celebration
description: Contains the celebration and the money (Efectos de Celebración), ready to use inside any lit 3D place, room or flat scene of a video - confetti with cannons and streamers (confeti), fireworks that light the place and write figures (fuegos artificiales), a rain of coins that bounce and pile up (lluvia de monedas), a rain of banknotes (lluvia de billetes, dinero), a party (fiesta), a price that bursts into coins - each with its light and its sound. Use whenever the user names one of them, when something is launched, won, reached or has an anniversary, or when a story speaks of money that is earned, raised, lost or spent. Never draw confetti, coins, banknotes or fireworks by hand.
---

# Celebration and money

They exist: the pieces have weight and metres, pass behind people and walls, land on tables, roofs and floor, and stay there. You say which one, at what hour and at which second.

| The user says | `kind` | What is seen | What is heard |
|---|---|---|---|
| **confeti**, papelitos, serpentinas | `"confetti"` | two cannons, streamers, papers that cover the floor | the pop, paper |
| **fuegos artificiales**, pirotecnia | `"fireworks"` | rockets behind the roofs, seven forms; each one lights the place with its colour | whistle, boom, crackle |
| **lluvia de monedas** | `"coins"` | gold coins that bounce, roll and make heaps | every coin that lands |
| **lluvia de billetes** | `"bills"` | banknotes that swing down as leaves | paper that flaps |
| **dinero**, jackpot | `"money"` | coins and banknotes | both |
| **fiesta** | `"party"` | fireworks behind, confetti in front | both |

## Ready to copy
```python
from vectorframes import Composition, Scene, Text
from vectorframes.celebration import celebration
from vectorframes.irasuto import Irasuto
from vectorframes.scenery import scenery

D = 5.0
ana = Irasuto("ana", hair="ponytail", top="hoodie", top_color="#f2b84f", finish="soft_chalk").feel("surprised")
party = celebration("fireworks", "night", shots=(0.8, 1.5, 2.1)).write("10M", at=2.9)      # 1. which, at what hour, and its seconds
street = scenery("tokyo-street", party.light).stand(ana, "street", tall=1.5)                      # 2. the place, with its light
composition = Composition(scenes=[Scene("s", D, background="#000000", elements=party.over(street, D))])   # 3. over()
```
- **A lit place**: `party.over(place, dur, camera)` gives all the elements, the place too. Characters stand in it **before**: nothing falls before their faces, and coins look for the floor beside them.
- **A flat scene**: `party.around(dur, hero, house, floor=1560)`. `floor`: the y where pieces stay. `background=` your own sky or colour; `clear=[(x0, y0, x1, y1)]` a box before which nothing falls (the faces of `Irasuto` are already known).
- **Sound**, in sound_design.py: `party.sound(design, s.start, s.duration)`, **after** `over` or `around` (it knows then where each coin landed). `gain=` moves all of it.
- **See it** without a video: `python -m vectorframes place park --celebration monedas --moment tarde --at 2.5`.

## What you choose
- `celebration(kind, when, strength=, shots=, at=, until=, colors=, sign=, wind=, seed=)`. `when`: dawn, morning, noon, afternoon, night, or in Spanish. `strength`: 0.3 a few, 0.6 normal, 1 all of it.
- `shots=(0.4, 2.0)`: the seconds at which each cannon or rocket **opens**, on the word (`s.T("ganó")`). `at` and `until`: the rain begins, the rain stops. Without them, money has been falling for a while and the floor is already covered, and confetti begins with its cannon.
- `colors=("#e4572e", "#ffc53d")`: those of the brand. `sign="€"`: `$`, `€`, `¥`, `£`, or `"star"` for the coins of a game.
- **Your own things in it**, before `over` or `around`, and do not add them to the scene again:
  - `.reveal(title, at=0.5)`: it appears with a jump out of the burst. For the confetti, the second of a cannon.
  - `.burst(price, at=1.2)`: it swells and becomes coins or papers: a price that disappears, a zero that is celebrated.
  - `.write("10M", at=2.9, hold=1.4, color="#ffd76a")`: sparks write it in the sky. Capitals, figures and signs; up to about 5 characters. In a place it looks for the open sky where it is read whole and largest; `x`, `y` and `size` are there to choose it yourself.

## With other effects
- Under a weather: `sky = weather("rain", "night")`, `party = celebration("bills", sky.light)`, `party.into(stall, D, camera)` and then `sky.over(stall, D, camera)`. Not with fireworks, `reveal` or `burst`.
- The pieces alone: `Paper` in `vectorframes.celebration`, `Coins` and `Bills` in `vectorframes.money`, `Show` and `Shell` in `vectorframes.fireworks`. In `vectorframes.celebration_sound`: `pop()`, `whistle()`, `boom()`, `coin()`, `register()` (a cash register), for `design.track(t, lambda: register())`.
- For sparks, dust or shock waves around a word, without a world: `vectorframes.particles`.

## When to use it
- It is the **pay-off**: once in a video, on the word. Confetti from the first second celebrates nothing.
- Money has two readings. It falls on somebody: they earn. Somebody is still and serious while it falls, or it falls behind them: others earn. Banknotes over an empty office: what was burnt.
- Irony works: confetti for a launch that failed, fireworks behind a server room in flames.
- Fireworks want the night and much sky: tokyo-street, coast, park, festival, temple. Coins and confetti want a clear floor in the lower third.

## Traps
- In a room, the fireworks stay outside and only their light comes in by the window. If nobody sees the window, nobody understands it: choose a place with sky.
- Do not cover the floor and write a title over it. Titles go high, on a plate; `reveal` already puts them over the pieces.
- Fireworks light the place smoothly, never three times in a second (epilepsy). Many `shots` close together keep the light up, they do not flash.
- `sound` before `over` fails; so does adding to the scene what you gave to `reveal`, `burst`.
- Judge three frames: the burst, one second later, and the last one, where the floor is full.
- No real banknote is copied: ours has a sign and a green or a colour of yours. Do not draw a face or the name of a bank on it.
- You cannot listen: do not say that it sounds good.

Finished, one scene for each: `examples/celebration.py`.
