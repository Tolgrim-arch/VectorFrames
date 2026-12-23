"""ShapeGuys: shapes and things with a personality, in a vertical video of 32 seconds without a word of voice.
    python -m vectorframes preview examples/shapeguys.py --count 32
    python examples/shapeguys.py && python -m vectorframes render examples/shapeguys.py -o shapeguys.mp4       # the first command makes its music and its effects"""

from pathlib import Path as File

from vectorframes import Audio, Composition, Ellipse, Rect, Scene, Text, animate
from vectorframes.moves import drop, leave, pop, swoosh
from vectorframes.shapeguys import ShapeGuy

W, H, BPM = 1080, 1920, 120
INK, PAPER = "#1d1b2a", "#fff6e6"
scenes, cast = [], []


def says(id, text, y, size, fill=INK, at=0.2, out=None, how=pop):
    return animate(Text(id, text=text, x=540, y=y, size=size, fill=fill, weight=900), how(at=at), *([leave(at=out)] if out else []))


def scene(id, duration, background, *elements, floor=None, guys=()):
    ground = [Rect(f"{id}_floor", x=540, y=(floor[0] + H) / 2, w=W, h=H - floor[0], fill=floor[1])] if floor else []
    cast.append((sum(s.duration for s in scenes), guys))
    scenes.append(Scene(id, duration, background, [*ground, *(e.element(duration) if isinstance(e, ShapeGuy) else e for e in elements)]))


# 1. a shape sleeps, and finds out that somebody is looking at it
one = ShapeGuy("one", "circle", y=1500, size=600).feel("asleep", sign=True).feel("shocked", at=1.5).act("startle", at=1.5).look("camera", at=1.5).feel("curious", at=2.2).look("left", at=2.25).look("right", at=2.75).look("camera", at=3.2).feel("happy", at=3.3).act("puff", at=3.35, amount=0.6)
one.signs[0] = ("zzz", 0.0, 1.45)
scene("wake", 4, "#ffd3bf", says("t1", "Una figura", 420, 150, at=0.1), says("t2", "con personalidad", 580, 112, "#d8431c", at=1.55), one, guys=[one])

# 2. all kinds of shapes, and each one is like that
kinds = [("star", 270, 760, "joyful", "top"), ("square", 800, 790, "bored", "right"), ("drop", 270, 1250, "sad", "left"), ("bolt", 810, 1240, "furious", "top"), ("flower", 270, 1720, "in_love", "bottom"), ("diamond", 810, 1720, "sly", "right")]
shapes = [ShapeGuy(f"k{n}", b, x=x, y=y, size=330).enter(side, at=0.1 + 0.25 * n, dur=0.75).feel(mood, at=0.8 + 0.25 * n, sign=mood in ("furious", "in_love", "joyful")) for n, (b, x, y, mood, side) in enumerate(kinds)]
shapes[0].act("spin", at=2.5)
shapes[1].look("up-left", at=2.7)
shapes[3].act("shiver", at=2.5)
shapes[5].look(shapes[4], at=2.4).act("brows", at=3.0)
scene("kinds", 4, "#2b2358", says("t3", "Cada una es así", 260, 116, PAPER, at=0.1), *shapes, guys=shapes)

# 3. only eyes, pupils and brows: a feeling on every beat
moods = [("neutral", "tranquilo"), ("curious", "curioso"), ("suspicious", "sospecha"), ("angry", "enfadado"), ("pleading", "por favor"), ("starstruck", "¡guau!"), ("dizzy", "mareado"), ("laughing", "feliz")]
many = ShapeGuy("many", "square", y=1400, size=680, idle=0.7)
labels = []
for n, (mood, name) in enumerate(moods):
    many.feel(mood, at=0.5 * n, dur=0.2)
    labels.append(animate(Text(f"m{n}", text=name, x=540, y=1640, size=110, fill="#ffffff", weight=900), pop(at=0.5 * n + 0.02, dur=0.2), *([leave(at=0.5 * n + 0.42, dur=0.08)] if n < 7 else [])))
many.act("stomp", at=1.55).act("puff", at=2.52, amount=0.7).act("wiggle", at=3.0, amount=0.6).act("hops", at=3.52)
scene("moods", 4, "#ff5d5d", says("t4", "Solo ojos y cejas", 330, 112, "#ffffff", at=0.05), many, *labels, guys=[many])

# 4. things too: a carrot falls in love with a bag
carrot = ShapeGuy("carrot", "carrot", x=290, y=1500, size=560, legs=True)
bag = ShapeGuy("bag", "bag", x=800, y=1500, size=400)
carrot.enter("left", at=-0.5, how="strut", dur=2.1).look(bag, at=1.7).feel("in_love", at=2.1, sign="hearts").act("hops", at=2.5).feel("shocked", at=4.0).feel("sad", at=4.4).act("sigh", at=4.4)
bag.enter("right", at=0.3, how="hop").look(carrot, at=2.3).feel("sceptical", at=2.75).feel("annoyed", at=3.45, look=(-0.6, 0)).act("no", at=3.5).look("right", at=4.35).feel("proud", at=4.4).leave("right", at=4.6)
scene("love", 6, "#c9efe2", says("t5", "También las cosas", 330, 100, at=0.1), carrot, bag, floor=(1380, "#9bdcc7"), guys=[carrot, bag])

# 5. somebody with a bad temper goes by
pencil = ShapeGuy("pencil", "pencil", x=-260, y=1620, size=620, legs=True).feel("furious", at=0).walk(1400, at=-0.1, how="march", dur=3.4).sign("steam", 0.6, 2.6)
trees = [ShapeGuy("tree", "tree", x=300, y=1330, size=520, legs=True), ShapeGuy("fungus", "mushroom", x=790, y=1330, size=360, legs=True)]
for n, g in enumerate(trees):
    g.feel("content", 0).feel("afraid", at=0.55 + 0.75 * n, sign=True).act("startle", at=0.6 + 0.75 * n, amount=0.6).look(pencil, at=0.55 + 0.75 * n).feel("relieved", at=3.15 + 0.2 * n).act("sigh", at=3.0 + 0.2 * n, amount=0.6)
scene("temper", 4, "#ffe08a", says("t6", "Con carácter", 330, 130, at=0.1), *trees, pencil, floor=(1240, "#f3c14f"), guys=[pencil, *trees])

# 6. they present a product, which was alive as well
gift = ShapeGuy("gift", "gift", y=1290, size=360, hover=0).feel("asleep", 0).enter("pop", at=0.5).feel("surprised", at=3.0).act("jump", at=3.0, amount=0.7).feel("winking", at=3.9)
bulb = ShapeGuy("bulb", "bulb", x=190, y=1640, size=390, legs=True).enter("left", at=-0.4, dur=1.3).look(gift, at=0.9).act("present", at=1.4).feel("starstruck", at=2.0).look(gift, at=2.0).feel("shocked", at=3.05).act("startle", at=3.08).feel("joyful", at=4.0)
mug = ShapeGuy("mug", "mug", x=880, y=1640, size=330, legs=True).enter("right", at=-0.4, dur=1.3).look(gift, at=0.9).act("present", at=1.9, side="left").feel("curious", at=2.4).feel("shocked", at=3.1).act("startle", at=3.13).feel("laughing", at=4.0).act("hops", at=4.1)
podium = [Rect("pod", x=540, y=1445, w=340, h=330, r=26, fill="#e0567f"), Ellipse("podt", x=540, y=1290, rx=170, ry=28, fill="#ff86a8")]
scene("present", 5, "#ffc4d3", says("t7", "Para presentar", 300, 118, at=0.1), says("t8", "lo que quieras", 440, 118, "#c22a5a", at=0.6), *podium, gift, bulb, mug, floor=(1420, "#ff9fb9"), guys=[gift, bulb, mug])

# 7. everybody dances
crowd = [("cactus", 190, 970, 255), ("phone", 540, 970, 255), ("apple", 880, 970, 240), ("heart", 200, 1360, 235), ("carrot", 540, 1360, 285), ("rocket", 880, 1360, 260), ("coin", 200, 1750, 240), ("gamepad", 540, 1750, 235), ("milk", 880, 1750, 255)]
feelings = ("happy", "cool", "joyful", "in_love", "laughing", "determined", "starstruck", "winking", "content")
dancers = [ShapeGuy(f"d{n}", b, x=x, y=y, size=s, legs=True).enter("pop", at=0.06 * n).feel(m, 0).dance(0.5, 4.75, bpm=BPM).act("jump", at=4.5) for n, ((b, x, y, s), m) in enumerate(zip(crowd, feelings, strict=True))]
scene("dance", 5, "#1f6bff", says("t9", "ShapeGuys", 400, 168, "#ffffff", at=0.2, how=drop), says("t10", "vectorframes", 540, 64, "#a9c8ff", at=0.7, how=swoosh), *dancers, guys=dancers[:2])

composition = Composition(W, H, 30, scenes, title="ShapeGuys")


def sound(out: str) -> None:
    from vectorframes.music import Score
    from vectorframes.sound import SoundDesign

    start = [a for a, _ in composition.windows()]
    s = SoundDesign(composition.duration, music=Score("playful", [(0.0, 1), (1.5, 2), (start[2], 3), (start[3], 2), (start[4], 3), (start[5], 2), (start[6], 3)], bpm=BPM), music_db=2)
    for at, guys in cast:
        for g in guys:
            g.sounds(s, at)
    s.ladder([start[2] + 0.5 * n for n in range(8)], "pop", gain=0.5)
    for t in start[1:]:
        s.transition(t, gain=0.4)
    s.export(out)


track = File(__file__).parent / "build" / "shapeguys.m4a"                     # build/ stays out of git
if track.exists():
    composition.audio = Audio(str(track))
if __name__ == "__main__":
    track.parent.mkdir(exist_ok=True)
    sound(str(track))
