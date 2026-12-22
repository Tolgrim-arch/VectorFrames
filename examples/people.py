"""Every pose and head of vectorframes.people: python -m vectorframes preview examples/people.py --at 0.5 2.1 2.3 2.5 2.7 2.9 3.6 4.4"""

from vectorframes import Composition, Rect, Scene, Text, keys
from vectorframes.people import HEADS, POSES, chair_above, person, person_above, pose, walk

INK, SKY = "#2b4356", "#f0b545"
composition = Composition(width=1080, height=1920, fps=30)
scene = Scene("people", 2.0)
scene.add(Rect("bg", x=540, y=960, w=1080, h=1920, fill=SKY))
SEATED = {"sit", "type", "slump", "ledge", "lean_back", "head_in_hands"}
for i, name in enumerate(POSES):
    x, y = 115 + i % 5 * 212, 300 + i // 5 * 320
    hip = name in SEATED
    scene.add(Rect(f"f{i}", x=x, y=y + 3 if not hip else y - 84, w=170 if not hip else 60, h=5, fill="#c98a2b"))
    scene.add(person(f"p{i}", name, x=x - 10, y=y if not hip else y - 106, size=0.62, color=INK, head=list(HEADS)[i % len(HEADS)], anchor="hip" if hip else "foot"))
    scene.add(Text(f"t{i}", text=name, x=x, y=y + 32, size=22, fill=INK))
for i in range(5):
    x = 140 + i * 200
    scene.add(chair_above(f"c{i}", "#e8e0cf", x=x, y=1720), *([person_above(f"a{i}", INK, "#0f1c26", x, 1720, seed=i)] if i else []))
composition.add(scene)

moves = Scene("moves", 2.6)
moves.add(Rect("bg", x=540, y=960, w=1080, h=1920, fill=SKY), Rect("floor", x=540, y=1610, w=1080, h=620, fill="#c98a2b"))
moves.add(person("walker", [*walk(0, 0.9), (1.4, "stand"), (1.7, pose("point", head=-6), "out")], x=keys((0, 150), (0.9, 150 + 2 * 165 * 1.4, "linear")), y=1300, size=1.4, color=INK, head="cap", anchor="ground"))
moves.add(person("other", [(0, "sit_floor"), (1.4, "sit_floor"), (1.9, "crouch"), (2.4, "stand")], x=930, y=1300, size=1.4, color="#5c7887", head="long", flip=True))
composition.add(moves)
