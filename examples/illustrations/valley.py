"""A landscape in planes of air: every plane is closer to the colour of the sky than the one before it. `python -m vectorframes draw examples/illustrations/valley.py --of hiker`"""

from vectorframes import Ellipse, Gradient, Group, Path, Rect
from vectorframes.character import Character
from vectorframes.colour import haze, shadow
from vectorframes.drawing import glow, tube
from vectorframes.faces import Face
from vectorframes.nature import bush, cloud, grass, ridge, rock, tree, water
from vectorframes.svgfile import illustration

W, H, SECONDS = 1080, 1350, 6.0
AIR, LAND, SUN = "#f6c99a", "#4d7a5a", -40                                      # the sun is low, behind on the right
sky = Rect("sky", x=W / 2, y=H / 2, w=W, h=H, fill=Gradient(("#5b7fa6", "#a9b3b5", AIR, "#fbe0b0")))
sun = Group("sun", x=700, y=500, children=[glow("halo", 420, "#fff0c0", strength=0.8), Ellipse("disc", rx=62, fill="#fff6dc")])
far = [ridge("alps", haze("#5a6f96", AIR, 0.55), kind="mountains", height=330, seed=4, y=700), ridge("alps2", haze("#4f6a86", AIR, 0.32), kind="mountains", height=200, seed=9, y=730),
       ridge("wood", haze(LAND, AIR, 0.38), kind="trees", height=95, seed=3, y=765), ridge("hill", haze(LAND, AIR, 0.2), height=110, seed=6, y=850)]
lake = water("lake", W, 210, "#6f93a3", y=835, light="#fff0cf")
shore = ridge("shore", haze(LAND, AIR, 0.08), height=70, seed=12, y=1010)
wood = [tree(f"pine{i}", "pine", h, haze(LAND, AIR, a), seed=i + 1, sun=SUN, x=x, y=y) for i, (x, y, h, a) in enumerate(((905, 985, 260, 0.22), (985, 1000, 330, 0.12), (1050, 1030, 400, 0.05), (120, 995, 240, 0.2)))]
near = Path("near", d="M-20 1130C180 1040 420 1060 640 1130S960 1190 1100 1150V1400H-20Z", fill=shadow(LAND, 0.25))
path = Path("path", d=tube([(640, 1420), (540, 1300), (570, 1200), (520, 1112)], (240, 150, 70, 16), "flat"), fill="#d9b27c")
oak = tree("oak", "round", 760, "#5c8a4a", seed=5, sun=SUN, x=170, y=1200)
hiker = Character("hiker", body="woman_average", skin="#eeb890", face=Face(eyes="small", iris="#4a3426", lashes="none", brows="soft", nose="button", mouth="brush", skull="oval"), x=560, y=1262, size=0.58, hair="tail", hair_color="#3a2230", top="hoodie", top_color="#d9573f", bottom_color="#3a4560", extras=("scarf",), accent="#f0c04e", turn=0.6, sun=SUN)
hiker.feel("happy").gaze(0.7, -0.3).pose("hips").pose("point", at=2.0).pose("hips", at=4.6)
composition = illustration(
    sky, sun, cloud("c1", 330, "#fbe6cf", seed=2, shade="#d9a98c", x=250, y=330), cloud("c2", 210, "#fbe6cf", seed=7, shade="#d9a98c", x=560, y=220), *far, lake, shore, *wood, near, path, oak, rock("stone", 170, "#8a8790", seed=3, x=890, y=1240, scale_x=-1), grass("g1", 260, 50, "#6f9a4c", x=880, y=1246),
    hiker.element(SECONDS), bush("b1", 420, "#3f6b48", seed=8, sun=SUN, flowers="#f4d27a", x=960, y=1365), grass("g2", 520, 95, "#4d7a45", seed=4, x=190, y=1356), width=W, height=H, background=AIR, duration=SECONDS)
