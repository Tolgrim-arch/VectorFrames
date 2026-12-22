"""The giant hand in four uses: it moves a person, swaps a word, brings a card, taps, flicks and approves.
    python -m vectorframes preview examples/bighand.py --count 16"""

from vectorframes import Composition, Group, Path, Rect, Scene, Text, keys
from vectorframes.bighand import BigHand
from vectorframes.character import Character

INK, PAPER, RED, GOLD, TEAL = "#22304a", "#f7f3ea", "#d9553f", "#f2c14e", "#8fc1b5"


def line(id, text, y, size=96, fill=INK, **kw):
    return Text(id, text=text, x=540, y=y, size=size, fill=fill, weight=900, **kw)


# 1. A person is taken from one block to the other: she is drawn where she starts; she falls to the height of her own floor.
lea = Character("lea", x=290, y=1300, size=0.95, hair="curly", skin="#a8683f", top="hoodie", top_color=RED, bottom_color=INK)
lea.feel("happy").feel("scared", at=0.95).feel("surprised", at=2.25).feel("proud", at=2.7).pose("cheer", at=1.05).pose("rest", at=2.45)
hand = BigHand("hand", arm="top right", sleeve=INK)
hand.grab(lea.element(3.6), at=0.95).move(480, 480, at=1.15, dur=0.45).move(800, 560, dur=0.55).release(at=2.3, fall="back").leave(at=2.5)
blocks = [Path(f"b{x}", d=f"M{x - 200} 1300H{x + 200}V1920H{x - 200}Z", fill="#4f7f78") for x in (290, 800)]
people = Scene("person", 3.6, background=TEAL).add(*blocks, hand.element(3.6))

# 2. One hand takes a word away and the other brings the true one.
word, truth = line("word", "TUYO", 900, 230, RED), line("truth", "ALQUILADO", 900, 160, RED)
takes = BigHand("takes", arm="right", skin="#8a573d", sleeve=RED, cuff=None).grab(word, at=0.9).leave(at=1.15, dur=0.45)
brings = BigHand("brings", arm="left", skin="#f3cdb0", sleeve=INK).bring(truth, at=2.0).release(at=2.15).leave(at=2.35)
words = Scene("words", 3.2, background=GOLD).add(line("w1", "Este juego es", 690, 120), takes.element(3.2), brings.element(3.2))

# 3. A card is brought by its corner, hangs from it, and covers what was there.
card = Group("card", x=540, y=880, children=[Rect("cb", w=800, h=460, r=40, fill=PAPER), Text("c1", text="Repo de la semana", y=-90, size=64, fill=RED, weight=800), Text("c2", text="12 400 estrellas", y=50, size=92, fill=INK, weight=900)])
gloved = BigHand("gloved", arm="top left", skin="#ffffff", shade="#c9d3e6", sleeve=RED, cuff=GOLD).bring(card, at=1.1, dur=0.9, swing=0.7).release(at=1.7, fall=170).leave(at=2.0)
cards = Scene("cards", 3.0, background=INK).add(gloved.element(3.0))

# 4. A tap on a button, and the finger sends the word out of the frame.
button = Group("button", x=540, y=1150, children=[Rect("bb", w=620, h=190, r=95, fill=INK), Text("bt", text="Borrar", size=100, fill=PAPER, weight=900)])
button.scale(keys((0.78, 1), (0.84, 0.92, "out"), (1.1, 1, "punch")))
no = line("no", "MITO", 780, 260, INK)
taps = BigHand("taps", arm="bottom right", sleeve=INK, finish="gouache").tap(640, 1170, at=0.8).flick(no, at=1.75).leave(at=1.95)
yes = BigHand("yes", arm="right", size=1.7, sleeve=INK, finish="gouache").pose("thumb").move(640, 860, at=2.1, dur=0.5, ease="punch")
flicks = Scene("flick", 3.4, background="#9cc4d6").add(button, taps.element(3.4), yes.element(3.4))

composition = Composition(scenes=[people, words, cards, flicks])
