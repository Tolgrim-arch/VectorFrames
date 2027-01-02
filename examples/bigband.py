"""Two original tunes for the band of the thirties, written by hand: a fight in D minor and a rag for running. Skill: vf-composing.

    python -m vectorframes music band examples/bigband.py -o /tmp/fight.mp3        # `song`; `rag` is the other one
"""
from vectorframes.bigband import Band
from vectorframes.pulse.clock import Clock

MINOR = "Dm6 | Dm6 | Gm6 | Dm6 | Em7b5 | A7 | Dm6 | A7"
BRIDGE = "Gm6 | Gm6 | Dm6 | Dm6 | E7 | E7 | A7 | A7"
song = Band(Clock(225, 45), MINOR, [
    (0, "toms bass hits:trombones"),
    (4, "drums bass piano A:trumpets answer:saxes", MINOR),
    (12, "drums bass piano B:saxes hits:trombones", BRIDGE),
    (20, "drums bass piano solo:clarinet pad:saxes", MINOR),
    (28, "toms bass solo:plunger hits:brass", MINOR),
    (36, "drums bass piano A:tutti", MINOR),
], tunes={
    "A": "D5:2 F5:2 A5:2 G#5:2 A5:4 -:4 | -:2 F5:2 A5:2 B5:2 A5:4 F5:4 | D5:2 G5:2 Bb5:2 A5:2 Bb5:4 -:4 | -:2 A5:2 F5:2 D5:2 F5:6 -:2 |"
         "E5:2 G5:2 Bb5:2 A5:2 G5:4 E5:4 | C#5:2 E5:2 G5:2 F#5:2 G5:4 A5:4 | F5:2 D5:2 -:2 A4:2 D5:8 | -:16",
    "B": "Bb4:6 D5:2 E5:8 | D5:6 Bb4:2 G4:8 | A4:6 D5:2 F5:8 | E5:4 D5:4 B4:4 A4:4 | G#4:6 B4:2 D5:8 | E5:4 D5:4 B4:4 G#4:4 |"
         "A4:2 C#5:2 E5:2 G5:2 Bb5:4 A5:4 | G5:4 E5:4 C#5:4 -:4",
}, breaks=(35,), seed=5, loop=False)

RAG = "C | A7 | D7 | G7 | C | A7 | D7 G7 | C"
TURN = "E7 | E7 | A7 | A7 | D7 | D7 | G7 | G7"
rag = Band(Clock(200, 37), RAG, [
    (0, "drums bass hits:brass", "D7 | G7 | C | G7"),
    (4, "drums bass piano A:clarinet", RAG),
    (12, "drums bass piano B:xylophone hits:trombones", TURN),
    (20, "drums bass piano solo:ragtime answer:trumpets", RAG),
    (28, "drums bass piano A:tutti", RAG),
], tunes={
    "A": "E5:2 G5:4 E5:2 G5:2 C6:4 G5:2 | A5:2 C#6:4 A5:2 G5:2 E5:4 -:2 | F#5:2 A5:4 F#5:2 A5:2 D6:4 C6:2 | B5:2 G5:4 F5:2 D5:4 -:4 |"
         "E5:2 G5:4 E5:2 G5:2 C6:4 G5:2 | A5:2 G5:2 E5:2 C#5:2 E5:4 A5:4 | F#5:2 A5:2 D6:2 C6:2 B5:2 G5:2 A5:2 B5:2 | C6:4 G5:2 E5:2 C5:4 -:4",
    "B": "G#5:2 B5:2 E6:2 B5:2 D6:4 B5:4 | -:2 G#5:2 B5:2 D6:2 B5:4 G#5:4 | A5:2 C#6:2 E6:2 C#6:2 G6:4 E6:4 | -:2 C#6:2 E6:2 G6:2 E6:4 C#6:4 |"
         "F#5:2 A5:2 D6:2 A5:2 C6:4 A5:4 | -:2 F#5:2 A5:2 C6:2 A5:4 F#5:4 | G5:2 B5:2 D6:2 F6:2 D6:2 B5:2 G5:2 B5:2 | D6:4 B5:4 G5:4 -:4",
}, feel="ragtime", breaks=(27,), seed=2, loop=False)
