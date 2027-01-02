"""One original tune in three moments of a story, as the battles of a role-playing game do: the meeting, the fight and the last stand. Skill: vf-composing.

    python -m vectorframes music band examples/battle.py -o /tmp/fight.mp3          # `song`; `meeting` and `last` with examples/battle.py:last
"""
from vectorframes.bigband import Band
from vectorframes.pulse.clock import Clock

THEME = ("A4:2 D5:2 E5:2 F5:4 E5:2 C5:4 | D5:6 A4:2 -:8 | A4:2 D5:2 E5:2 F5:4 G5:2 A5:4 | G5:6 E5:2 C5:8 |"
         "Bb4:2 D5:2 F5:2 A5:4 G5:2 F5:4 | E5:4 C5:4 G5:4 E5:4 | F5:2 E5:2 D5:4 Bb4:4 D5:4 | C#5:4 E5:4 A5:8")
LIGHT = ("A4:2 D5:1 E5:1 F5:2 E5:2 -:2 C5:2 E5:2 C5:2 | D5:2 D5:1 D5:1 A4:2 D5:2 -:8 | A4:2 D5:1 E5:1 F5:2 G5:2 -:2 A5:2 G5:2 F5:2 | G5:2 G5:1 G5:1 E5:2 C5:2 -:8 |"
         "Bb4:2 D5:1 F5:1 A5:2 G5:2 -:2 F5:2 G5:2 F5:2 | E5:2 C5:2 G5:2 E5:2 C5:2 E5:2 G5:2 E5:2 | F5:2 E5:2 D5:2 -:2 Bb4:2 D5:2 G5:2 D5:2 | C#5:2 E5:2 A5:2 E5:2 C#5:4 -:4")
SLOW = "F5:12 E5:4 | G5:12 C5:4 | A5:8 G5:4 F5:4 | E5:16 | D5:12 F5:4 | Bb5:8 A5:4 G5:4 | A5:8 E5:4 D5:4 | E5:8 C#5:8"
A, B = "Dm | Dm | F | C | Bb | C | Gm | A", "Bb | C | F | Am | Bb | Gm | Asus4 | A"
A2 = "Em | Em | G | D | C | D | Am | B"                                        # two semitones higher

meeting = Band(Clock(150, 29), A, [
    (0, "drums bass arp", "Dm | C | Bb | A"),
    (4, "drums bass piano L:chip_lead", A),
    (12, "half bass arp B:bell pad:strings", B),
    (20, "drums bass arp L:chip_lead L-12:synth_keys hits:chips", A),
], tunes={"L": LIGHT, "B": SLOW}, feel="chip", loop=False, old=0.0)

song = Band(Clock(180, 45), A, [
    (0, "drums bass guitar hits:strings", "Dm | Dm | Bb | C"),
    (4, "drums bass guitar A:chip_lead", A),
    (12, "drums bass guitar arp A:strings A:chip_lead", A),
    (20, "half bass arp B:grand B:strings", B),
    (28, "drums bass guitar B:guitar hits:strings", B),
    (36, "drums bass guitar arp A+2:guitar A+2:strings A+2:chip_lead", A2),
], tunes={"A": THEME, "B": SLOW}, feel="battle", loop=False, old=0.0)

last = Band(Clock(200, 53), A, [
    (0, "arp A:grand", A),                                                       # alone, as a memory
    (8, "toms bass guitar pad:strings hits:brass", "Dm | Dm | Bb | A"),
    (12, "drums bass guitar arp A:trumpets A:strings", A),
    (20, "drums bass guitar arp B:strings B:guitar", B),
    (28, "half bass piano B:chip_lead pad:strings", B),
    (36, "toms bass guitar pad:strings hits:brass", "Dm | C | Bb | B"),
    (40, "drums bass guitar arp A+2:guitar A+2:strings A+2:trumpets", A2),
    (48, "drums bass guitar arp hits:brass pad:strings", "C | D | C | D | Em"),
], tunes={"A": THEME, "B": SLOW}, feel="battle", loop=False, old=0.0)
