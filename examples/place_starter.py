"""The smallest whole place: a bus stop. Copy it and change it (skill vf-places).
    python -m vectorframes place examples/place_starter.py                    # its five moments, in one sheet"""

from vectorframes.colour import mix, shadow
from vectorframes.places import Place


def place(light="morning"):
    p = Place(light, horizon=1165, eye=1.55, turn=-16, lens=1.16, focus=(-1.4, 1.4, 6.4), seed=4)
    p.spots = {"kerb": (-2.75, 5.35), "bench": (-0.95, 5.9)}
    r = p.r
    vary = lambda c, k=0.2: mix(c, r.choice(("#ffffff", "#e79a62", "#7c8fb8")), r.uniform(0.03, k))

    # 1. the ground, never empty: road, kerb, slabs that differ
    p.add((p.lay(-16, 0.6, 14, 4.6, -0.12), "#d3c4b8"), marks=[*[(p.lay(-9 + i * 1.9, 2.9, -7.9 + i * 1.9, 3.05, -0.12), "#f6ecd6") for i in range(9)], *p.dabs(60, -5, 4, 1.6, 4.4, "#d3c4b8", -0.12)], casts=False)
    p.add((p.front(-16, -0.12, 14, 0, 4.6), "#c2ab90"), casts=False)
    p.add((p.lay(-16, 4.6, 14, 30, 0), "#d9c3a4"), marks=[(p.wobble(p.lay(-9 + i * 0.95, 4.72 + j * 1.0, -8.08 + i * 0.95, 5.69 + j * 1.0)), vary("#ead9bf", 0.16)) for i in range(18) for j in range(3)], casts=False)

    # 2. behind: a wall with its hedge, a house, far trees
    p.crown(-6.5, 3.4, 19, 9, 6.5, seed=3, takes=False, casts=False, far=0.25)
    p.crown(1.5, 3.0, 18, 7, 5.5, seed=8, takes=False, casts=False, far=0.2)
    p.box(-6.6, 0, 10.4, 4.3, 5.2, 4, "#f3dfbb", side="#e4c79d", marks=[(p.front(-6.6, 0, -2.3, 0.7, 10.4), "#b87750")])
    p.window(-5.5, 2.6, -4.2, 4.2, 10.4, 2, 3, "#b87750")
    p.window(-3.6, 2.6, -2.8, 4.2, 10.4, 2, 3, "#b87750", on=0)                                       # nobody at home: not every window is lit
    p.tiles((-7.0, 5.1, 9.8), (-1.9, 5.1, 9.8), (-1.9, 7.0, 12.4), (-7.0, 7.0, 12.4), "#c9795f", 20, 6)
    p.box(-7.0, 4.98, 9.78, 5.1, 0.13, 0.08, "#b87750")                                               # the edge of a roof has thickness, and its end is closed
    p.add(([(-2.3, 5.2, 10.4), (-2.3, 5.2, 14.4), (-2.3, 6.95, 12.4)], "#e4c79d"))
    p.box(-9, 0, 8.6, 13, 1.1, 0.2, "#e9d5b2", top="#fbf0d8")
    p.leaves(-1.6, 1.25, 8.5, 5.6, 0.9, 150, size=(0.12, 0.24))

    # 3. what the place is about: a shelter with its bench, its poster and its lamp
    a, b, z = -1.95, 0.55, 5.9
    p.add((p.front(a, 0.35, b, 2.35, z + 0.9), "#a9cdd0"), marks=[(p.front(a + i * 0.83, 0.35, a + i * 0.83 + 0.05, 2.35, z + 0.9), "#4f8f86") for i in range(4)], casts=False)
    for x in (a, b - 0.08):
        p.box(x, 0, z + 0.85, 0.08, 2.45, 0.08, "#4f8f86")
    p.box(a - 0.25, 2.42, z - 0.35, b - a + 0.5, 0.14, 1.45, "#e0705a", top="#ea8a72", side="#c75f4c")
    p.box(a + 0.3, 0.42, z + 0.35, b - a - 0.6, 0.07, 0.4, "#c98a5e", top="#dca377")
    for x in (a + 0.45, b - 0.6):
        p.box(x, 0, z + 0.4, 0.1, 0.42, 0.3, shadow("#c98a5e", 0.3))
    p.add((p.front(-0.35, 0.85, 0.3, 1.95, z + 0.88), "#fbf0d8"), marks=[(p.front(-0.28, 1.25, 0.23, 1.85, z + 0.88), "#efc46c"), (p.front(-0.28, 0.98, 0.1, 1.06, z + 0.88), "#4b4a63")], casts=False)
    p.box(a + 0.5, 2.36, z + 0.2, 1.4, 0.05, 0.1, p.glow("#fbf0d8", "#fff0c4"), casts=False)
    p.lamp(-0.75, 2.3, z + 0.2, reach=4.2, halo=0.5)                                                  # 4. a source of light for the night, just under what shines
    p.box(-3.35, 0, 5.5, 0.07, 2.9, 0.07, "#6d7796")                                                  # the post of the stop
    p.drum(-3.315, 2.55, 5.53, 0.03, 0.02, "#6d7796", casts=False)
    p.box(-3.62, 2.35, 5.46, 0.62, 0.62, 0.04, "#5b8fc4", marks=[(p.front(-3.5, 2.52, -3.12, 2.8, 5.46), "#fbf0d8"), (p.front(-3.46, 2.64, -3.16, 2.75, 5.46), "#5b8fc4")])
    p.pot(0.95, 5.5, 0.42, 0.5, "#d98a6a")

    # 5. out of the picture: a branch whose shadow fills the empty floor
    p.bough(*((3.2, 3.0, 1.2) if p.light.sun[0] < 0 else (-4.3, 3.0, 0.2)), 3.2, 1.8)
    return p
