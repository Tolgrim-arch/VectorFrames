"""6-second vertical demo spot (1080x1920): mascot + bezier pops + staggered text + wiggle."""

from vectorframes import Composition, Ellipse, Group, Rect, Scene, Text, keys, loop, pop_in, stagger, wiggle

W, H = 1080, 1920
INK, CREAM, CORAL, MINT = "#1d1b2e", "#fff4e2", "#ff6b5a", "#3ccfa5"


def mascot(prefix: str, t0: float) -> Group:
    body = Ellipse(f"{prefix}body", rx=280, ry=310, fill=CORAL)
    belly = Ellipse(f"{prefix}belly", y=90, rx=180, ry=165, fill=CREAM)
    eyes = [Group(f"{prefix}eye{i}", x=dx, y=-95, children=[Ellipse(f"{prefix}eyew{i}", rx=50, ry=58, fill="#ffffff"),
                                                           Ellipse(f"{prefix}pupil{i}", x=9, y=9, rx=24, ry=30, fill=INK)])
            for i, dx in enumerate((-105, 105))]
    for e in eyes:  # blink loop
        e.scale_y = loop((0, 1), (2.2, 1), (2.28, 0.1, "in"), (2.36, 1, "out"), mode="cycle")
    g = Group(f"{prefix}mascot", x=W / 2, y=1420, children=[body, belly, *eyes])
    g.y = keys((t0, 2300), (t0 + 0.6, 1420, "punch"))
    g.rotation = wiggle(1.3, 4, seed=7)
    g.scale_x = loop((0, 1), (0.5, 1.04, "smooth"), (1.0, 1, "smooth"))  # breathe / squash
    g.scale_y = loop((0, 1), (0.5, 0.96, "smooth"), (1.0, 1, "smooth"))
    return g


def scene_hook() -> Scene:
    s = Scene("hook", duration=3.0, background=MINT)
    s.add(Ellipse("sun", x=W / 2, y=700, rx=520, ry=520, fill="#ffe08a").scale(pop_in(0.0, dur=0.7, ease="back_out")))
    s.add(Ellipse("floor", x=W / 2, y=1800, rx=700, ry=200, fill="#2fb48e"))
    s.add(mascot("m_", 0.2))
    for i, (word, t) in enumerate(zip(("TU", "MARCA", "AQUÍ"), stagger(3, 0.6, 0.18), strict=True)):
        s.add(Text(f"w{i}", text=word, x=W / 2, y=330 + i * 150, size=150, fill=INK).scale(pop_in(t)))
    return s


def scene_cta() -> Scene:
    s = Scene("cta", duration=3.0, background=INK)
    s.add(Rect("card", x=W / 2, y=H / 2, w=860, h=1100, r=60, fill=CREAM).scale(pop_in(0.0, dur=0.6, ease="back_out")))
    s.add(Text("title", text="-30%", x=W / 2, y=760, size=260, fill=CORAL, rotation=wiggle(2.0, 3, seed=3)).scale(pop_in(0.25)))
    s.add(Text("sub", text="solo esta semana", x=W / 2, y=keys((0.5, 980), (0.9, 920, "snappy")), size=72, weight=600, fill=INK,
               opacity=keys((0.5, 0), (0.9, 1))))
    btn = Group("btn", x=W / 2, y=1260, children=[Rect("btnbg", w=600, h=150, r=75, fill=CORAL),
                                                    Text("btntx", text="COMPRAR", size=72, fill="#ffffff")])
    btn.scale(loop((1.0, 1), (1.4, 1.08, "smooth"), (1.8, 1, "smooth"), mode="cycle"))
    btn.opacity = keys((0.8, 0), (1.0, 1))
    s.add(btn)
    return s


composition = Composition(width=W, height=H, fps=30, title="VectorFrames demo spot").add(scene_hook(), scene_cta())
