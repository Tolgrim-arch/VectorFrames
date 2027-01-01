"""Prueba 16:9 de 60 s: por qué tu PC usa RAM antes que el disco. Sin voz, todo en pantalla."""
from vectorframes import Composition, Ellipse, Group, Rect, Scene, Text, keys

INK, PAPER, RED, BLUE, GREEN = "#1c1b19", "#f3efe6", "#c8553d", "#33586b", "#4f8a5b"
W, H = 1920, 1080

def title(id, s, sub=None):
    els = [Text(f"{id}t", text=s, size=86, weight=800, fill=INK, x=W/2, y=H/2 - 60)]
    if sub:
        els.append(Text(f"{id}s", text=sub, size=44, weight=500, fill=BLUE, x=W/2, y=H/2 + 60))
    return els

def bar(id, left, y, w, color, label):
    # Rect and Text take their CENTRE as x, so a bar that starts at `left` is drawn at left + w/2
    cx = left + w / 2
    return [Rect(f"{id}r", x=cx, y=y, w=w, h=70, r=12, fill=color),
            Text(f"{id}l", text=label, size=34, weight=700, fill=INK, x=cx, y=y - 50)]

scenes = [
    Scene("intro", 8, background=PAPER, elements=title("i", "¿Por qué tu PC va lenta?", "Una explicación en 60 segundos")),
    Scene("ram", 12, background=PAPER, elements=[
        Text("rt", text="RAM: memoria rápida y cercana", size=64, weight=800, fill=INK, x=W/2, y=200),
        *bar("a", 300, 500, 1188, BLUE, "RAM: microsegundos (nanosegundos de acceso)"),
        *bar("b", 300, 760, 120, RED, "Disco SSD: décimas de milisegundo o más"),
    ]),
    Scene("disk", 12, background=PAPER, elements=[
        Text("dt", text="Cuando la RAM se llena", size=64, weight=800, fill=INK, x=W/2, y=200),
        Ellipse("e1", x=W/2, y=H/2, rx=160, ry=160, fill=GREEN),
        Text("e1t", text="Swap", size=48, weight=800, fill=PAPER, x=W/2, y=H/2 + 16),
        Text("dn", text="El sistema mueve datos al disco y todo se nota más lento", size=40, weight=500, fill=INK, x=W/2, y=H - 160),
    ]),
    Scene("tips", 14, background=PAPER, elements=[
        Text("tt", text="Qué puedes hacer", size=64, weight=800, fill=INK, x=W/2, y=180),
        Text("t1", text="1. Cierra pestañas y programas que no uses", size=44, weight=500, fill=INK, x=W/2, y=420),
        Text("t2", text="2. Revisa qué consume más memoria", size=44, weight=500, fill=INK, x=W/2, y=520),
        Text("t3", text="3. Si siempre se llena, amplía la RAM", size=44, weight=500, fill=INK, x=W/2, y=620),
    ]),
    Scene("end", 10, background=INK, elements=title("e", "Memoria rápida, disco lento", "VectorFrames · prueba 16:9")),
]
composition = Composition(W, H, 30, scenes)
