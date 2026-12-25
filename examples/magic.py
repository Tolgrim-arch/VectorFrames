"""Energy and magic over ready places: a portal that somebody jumps out of, three auras, points of light, speed lines, a word that a portal drinks, and three ways to pass from one place to the next.
    python -m vectorframes preview examples/magic.py --real --at 1.1 2.0        # as in the video, with its 3D places
    python examples/magic.py                                                  # its sound; then
    python -m vectorframes render examples/magic.py -o out.mp4"""

from pathlib import Path as File

from vectorframes import Audio, Composition, Group, Rect, Scene, Text, keys
from vectorframes.energy import comet, conjure
from vectorframes.irasuto import Irasuto
from vectorframes.magic import magic, passage
from vectorframes.places import Camera
from vectorframes.scenery import scenery

INK, PAPER = "#22304a", "#fff6e2"
scenes, sounds = [], []


def ana(mood, pose, **kw):
    look = {"hair": "ponytail", "top": "hoodie", "top_color": "#f2b84f", "finish": "soft_chalk", **kw}
    return Irasuto("ana", **look).feel(mood).pose(pose)


def title(id, text, y=300, x=540):
    wide = 62 * len(text) + 90
    return Group(id, x=x, y=y, children=[Rect(f"{id}_p", w=wide, h=150, r=30, fill=PAPER), Text(f"{id}_t", text=text, x=0, y=0, size=92, fill=INK, weight=900)])


def show(slug, dur, elements, *heard):
    scenes.append(Scene(slug, dur, background="#000000", elements=elements))
    sounds.append(heard)


# 1. a door opens in the wood, she jumps out of it, and it closes behind her
D, hero = 4.6, ana("excited", "cheer")
m = magic("violet")
m.portal((0.75, 6.6), at=0.5, until=3.5).bring(hero, (-0.45, 4.4), at=1.5)
m.motes("float")
show("portal", D, [*m.over(scenery("forest", "night"), D, Camera(zoom=keys((0, 1), (D, 1.1, "smooth")))), title("t", "Portal")], m)

# 2. an aura of power, with the lines of a manga
D, hero = 3.8, ana("angry", "guts")
m = magic("gold").aura("power", at=0.8, on=hero).lines("focus", at=0.8, until=2.0, on=hero)
show("poder", D, [*m.over(scenery("quiet-street", "afternoon").stand(hero, 0.0, 4.6, 1.6), D), title("t", "Aura de poder")], m)

# 3. an aura of calm, with lights that turn around her
D, hero = 3.6, ana("relieved", "pray")
m = magic("blue").aura("calm", at=0.6, on=hero).motes("swirl", at=0.6, on=hero, n=44).motes("rise", n=40)
show("calma", D, [*m.over(scenery("temple", "night").stand(hero, 0.0, 4.8, 1.6), D), title("t", "Aura de calma")], m)

# 4. the bad one; at the end, a whip to the beach
D = 3.8
beach_time = 4.6
gold = magic("gold").motes("fall", n=70)
logo = conjure(title("logo", "¡Nuevo!", 620), at=1.7, color="gold")
beach = [*gold.over(scenery("coast", "noon").stand(ana("happy", "present"), -0.5, 4.6, 1.6), beach_time), logo, comet("spell", "M640 1130Q1010 960 860 690Q730 500 540 610", at=0.75, dur=0.95, color="gold"), title("tb", "Partículas")]
hero = ana("smug", "crossed", hair="short", top="jacket", top_color="#3a3550")
m = magic("dark").aura("dark", at=0.6, on=hero)
show("oscura", D, passage("speed", [*m.over(scenery("server-room", "night").stand(hero, 0.0, 4.4, 1.6), D), title("t", "Aura oscura")], beach, D, color="violet"), m, "speed")

# 5. glitter, a spell and a sign made of light; at the end, a wave of lights to the city
D = beach_time
city_time = 5.0
hero = ana("surprised", "point")
gate = magic("blue")
far = scenery("desert", "afternoon").stand(ana("happy", "wave"), 0.0, 4.6, 1.6)
desert = [far.element("dunes", 2.0), title("te", "Otro mundo")]
gate.portal((0.55, 6.2), at=0.7, to=desert, dur=1.2).take(title("word", "Ciudad", 360, 400), at=1.7, dur=1.0)
gate.lines("warp", at=3.7)
city = gate.over(scenery("tokyo-street", "night").stand(hero, -0.75, 4.4, 1.6), city_time)
show("particulas", D, passage("sparkle", beach, city, D, color="gold"), gold, "logo", "sparkle")

# 6. a door to another place that swallows the title and then the whole picture
show("ciudad", city_time, city, gate)
show("desierto", 2.0, desert)

composition = Composition(scenes=scenes)


def sound(out):
    from vectorframes.magic_sound import chimes, whip
    from vectorframes.sound import SoundDesign

    design, t = SoundDesign(composition.duration), 0.0
    for s, heard in zip(scenes, sounds, strict=True):
        for one in heard:
            if one == "speed":
                design.track(t + s.duration - 0.55, lambda: whip(0.55))
            elif one == "sparkle":
                design.track(t + s.duration - 1.1, lambda: chimes(1.1, seed=5))
            elif one == "logo":
                design.track(t + 0.75, lambda: chimes(0.95, seed=3))
            else:
                one.sound(design, t, s.duration)
        t += s.duration
    design.export(out)


track = File(__file__).parent / "build" / "magic.m4a"                         # build/ stays out of git
if track.exists():
    composition.audio = Audio(str(track))
if __name__ == "__main__":
    track.parent.mkdir(exist_ok=True)
    sound(str(track))
