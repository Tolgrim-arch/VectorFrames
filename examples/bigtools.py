"""The four giant tools in the hand of the Mano Gigante: it writes, rubs out, attracts and looks closely. Alone, they are in examples/tools.py.
    python -m vectorframes preview examples/bigtools.py --count 20"""

from vectorframes import BigEraser, BigHand, BigLens, BigMagnet, BigPencil, Composition, Ellipse, Group, Rect, Scene, Text, keys
from vectorframes.character import Character

INK, PAPER, RED, GOLD, TEAL, SKY = "#22304a", "#f7f3ea", "#d9553f", "#f2c14e", "#8fc1b5", "#9cc4d6"


def line(id, text, y, size=96, fill=INK, x=540, **kw):
    return Text(id, text=text, x=x, y=y, size=size, fill=fill, weight=900, **kw)


# 1. The pencil writes a promise, underlines it and adds the small print.
pencil = BigPencil("pencil", width=24).write("GRATIS*", 540, 860, 230, at=0.6, dur=1.3).underline(dur=0.45, color=RED).write("*CON ANUNCIOS", 540, 1200, 84, dur=1.1, width=13).leave(at=4.2)
write = Scene("pencil", 4.9, background=PAPER).add(line("p1", "Este juego es", 600, 110), BigHand("hand", arm="bottom right", sleeve=INK).use(pencil).element(4.9))

# 2. The eraser takes away the two words that were not true.
eraser = BigEraser("eraser").erase(line("e3", "para siempre", 960, 150, RED), at=1.1, dur=1.5).leave(at=2.9)
rub = Scene("eraser", 3.8, background=TEAL).add(line("e1", "Tu juego", 640, 190), line("e2", "es tuyo", 800, 130), BigHand("hand", arm="right", skin="#8a573d", sleeve=GOLD).use(eraser).element(3.8))

# 3. The magnet takes the coins, and then the player.
coin = lambda id, x, y: Group(id, x=x, y=y, children=[Ellipse(f"{id}a", rx=62, fill="#c98a2a"), Ellipse(f"{id}b", x=-5, y=-5, rx=54, fill=GOLD), Text(f"{id}c", text="$", x=-5, y=-3, size=72, fill="#a8691f", weight=900)])
coins = [coin(f"k{i}", *p) for i, p in enumerate([(200, 1150), (330, 1330), (190, 1500), (850, 1130), (770, 1300), (900, 1480)])]
leo = Character("leo", x=540, y=1600, size=1.15, body="man_slim", hair="curly", skin="#f0c4a0", top="hoodie", top_color=RED, bottom_color=INK)
leo.feel("happy").feel("surprised", at=1.0).feel("scared", at=1.9).pose("cheer", at=2.05)
body = leo.element(4.4)
floor = body.children.pop(0)                                                   # the shadow stays on the ground when the player leaves it
floor.x, floor.y, floor.opacity = leo.x, leo.y, keys((2.35, 1), (2.6, 0))
magnet = BigMagnet("magnet", color="#3f6f9a").move(540, 640, at=0.2, dur=0.6).pull(*coins, at=1.1, dur=0.5).pull(body, at=2.3, dur=0.45).leave(at=3.2, dur=0.6)
pull = Scene("magnet", 4.4, background="#f3b39b").add(Rect("floor", x=540, y=1760, w=1080, h=320, fill="#d98a72"), floor, BigHand("hand", arm="top", sleeve=INK).use(magnet).element(4.4))

# 4. The glass finds what the contract says between its lines.
rows = [Rect(f"r{i}", x=250 + w / 2, y=640 + 74 * i, w=w, h=16, r=8, fill="#b9c0cc") for i, w in enumerate([560, 520, 580, 470, 550, 580, 390, 540, 500, 300])]
page = Group("page", children=[Rect("sheet", x=540, y=930, w=760, h=1060, r=26, fill="#ffffff"), line("title", "Términos", 520, 84), *rows])
secret = [line("s1", "vendemos", 965, 46, RED), line("s2", "tus datos", 1012, 46, RED)]
lens = BigLens("lens", page, inside=[Rect("s0", x=540, y=988, w=590, h=112, fill="#ffffff"), *secret], paper=SKY, zoom=2, r=270, handle=RED).move(380, 640, at=0.2, dur=0.6).move(640, 760, dur=0.7).move(540, 988, dur=0.7).leave(at=3.9)
glass = Scene("lens", 4.6, background=SKY).add(BigHand("hand", arm="bottom right", sleeve=INK).use(lens).element(4.6))

composition = Composition(scenes=[write, rub, pull, glass])
