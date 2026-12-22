"""The painted style, and a handmade finish on chosen things only: the two people, the stall and the lanterns are painted; the sky, the floor
and the far houses stay clean. `python -m vectorframes draw examples/illustrations/night_market.py --of vendor buyer`"""

from vectorframes import Ellipse, Gradient, Group, Path, Rect, loop
from vectorframes.colour import light, shadow
from vectorframes.drawing import blob, contact, curve, glow, soft
from vectorframes.faces import Face
from vectorframes.finish import Finish
from vectorframes.painted import Painted
from vectorframes.svgfile import illustration

W, H, SECONDS = 1080, 1350, 6.0
DUSK, FAR, FLOOR, WOOD, RED, CREAM = "#3f4a68", "#59607c", "#8b7a78", "#8a5f45", "#b5533f", "#eadcc3"

sky = Rect("sky", x=W / 2, y=H / 2, w=W, h=H, fill=Gradient((DUSK, "#8f7f92", "#d9a88c", "#d9a88c")))
houses = Path("houses", d="M-20 760V430L70 370L160 430V500H250V350H430V540H520L600 470L680 540V400H860V480H930L1010 410L1100 480V760Z", fill=FAR)
panes = Path("panes", d="".join(f"M{x} {y}h34v46h-34z" for x, y in ((40, 520), (100, 520), (290, 410), (350, 410), (290, 490), (720, 460), (790, 460), (980, 540))), fill="#e8bf7a", opacity=0.75)
floor = Rect("floor", x=W / 2, y=1040, w=W, h=640, fill=FLOOR)

fruit = lambda id, color, seed: Path(id, d=blob(24, 22, seed=seed, wobble=0.06), fill=color)
crate = lambda id, x, colors: Group(id, x=x, y=905, children=[*[Group(f"{id}_{i}", x=-62 + 41 * (i % 4) + 20 * (i // 4), y=-8 - 30 * (i // 4), children=[fruit(f"{id}_f{i}", colors[i % len(colors)], i + 1)]) for i in range(7)],
                                                               Path(f"{id}_b", d=soft([(-92, 0), (92, 0), (82, 62), (-82, 62)], 5), fill=light(WOOD, 0.25)), Path(f"{id}_l", d=soft([(-86, 28), (86, 28), (85, 34), (-85, 34)], 1), fill=shadow(WOOD, 0.3))])
stripes = [Path(f"aw{i}", d=curve([(130 + 100 * i, 470, "corner"), (230 + 100 * i, 470, "corner"), (236 + 104 * i - 4 * i, 560, "corner"), (180 + 100 * i, 592), (124 + 100 * i, 560, "corner")]), fill=RED if i % 2 == 0 else CREAM) for i in range(5)]
back = Group("back", finish="gouache", children=[Path("posts", d="M160 370H186V1130H160ZM574 370H600V1130H574Z", fill=shadow(WOOD, 0.4))])
stall = Group("stall", finish="gouache", children=[Path("counter", d=soft([(110, 960), (650, 960), (634, 1222), (126, 1222)], 6), fill=WOOD), Path("dark", d=soft([(470, 984), (648, 984), (634, 1222), (456, 1222)], 6), fill=shadow(WOOD, 0.35)),
                                                   Path("top", d=soft([(90, 944), (670, 944), (670, 984), (90, 984)], 5), fill=light(WOOD, 0.35))])
awning = Group("awning", y=-112, finish="gouache", children=[*stripes, Path("bar", d=soft([(118, 452), (642, 452), (642, 484), (118, 484)], 5), fill=shadow(RED, 0.5))])
goods = Group("goods", finish=Finish("gouache", edge=2), children=[crate("figs", 240, ("#7a4660", "#8f5a70")), crate("pears", 500, ("#b9b05a", "#a3a04e"))])


def lantern(id: str, x: float, y: float, seconds: float) -> Group:
    """It hangs from its string, so it swings from there."""
    paper = Group(f"{id}_p", finish="gouache", children=[Path(f"{id}_b", d=soft([(-38, 60), (38, 60), (50, 105), (38, 150), (-38, 150), (-50, 105)], 14), fill="#f0b65a"), Path(f"{id}_c", d="M-26 50H26V64H-26ZM-26 146H26V160H-26Z", fill=shadow(RED, 0.4))])
    return Group(id, x=x, y=y, rotation=loop((0, -3), (seconds, 3, "sine_in_out"), (2 * seconds, -3, "sine_in_out")), children=[Path(f"{id}_s", d="M0 -90V56", fill=None, stroke="#2f3046", stroke_width=4), glow(f"{id}_g", 190, "#ffcf7d", y=105, strength=0.4), paper])


vendor = Painted("vendor", body="woman_big", face=Face(eyes="almond", iris="#6b3f2a", lashes="upper", lid="#8a5a50", brows="arched", nose="button", mouth="full", lips="#a8433f", skull="round"), x=372, y=1200, size=0.98, hair="bun", hair_color="#3a2b30", top="sweater", top_color="#6f8a7c", extras=("scarf",), accent="#d9a14a", skin="#c98d68", turn=0.45, stance="still")
vendor.feel("neutral").feel("happy", at=1.0).feel("laugh", at=3.4).feel("happy", at=4.8).gaze(0.7, 0.1).pose("rest").pose("present", at=0.8).pose("explain", at=3.3).talk(1.2, 2.8)
fig = Group("fig", y=26, x=-10, children=[Ellipse("fig_t", y=34, rx=5, ry=10, fill="#4e5a3a"), Path("fig_b", d=blob(30, 32, seed=3, wobble=0.06), fill="#7a4660")])
buyer = Painted("buyer", body="man_slim", face=Face(eyes="oval", iris="#4f7f74", brows="straight", nose="aquiline", mouth="line", skull="long"), skin="#f0c0a0", x=840, y=1262, size=1.06, hair="bowl", hair_color="#54423c", top="coat", top_color="#a8553f", bottom_color="#3f4258", shoes="boots", shoe_color="#4a3a3c", accent="#e2c48a", turn=-0.45, seed=3, held=fig)
buyer.feel("thinking", look=(-0.7, 0.2)).feel("surprised", at=3.0).feel("happy", at=4.2).gaze(-0.7, 0.1).pose("offer").pose("think", at=1.6).pose("offer", at=3.2)
composition = illustration(sky, houses, panes, floor, contact("shade", 640, x=380, y=1220), back, vendor.element(SECONDS), stall, goods, awning, lantern("l1", 720, 60, 1.5), lantern("l2", 905, 5, 3.0), lantern("l3", 70, 20, 1.5),
                           buyer.element(SECONDS), width=W, height=H, background=DUSK, duration=SECONDS)
