"""Destruction over any scene: an explosion, a fire, smoke, debris, cracks, an earthquake. They stand in the place, light it, throw shadows, shake the camera and break your words.

    from vectorframes.destruction import Destruction
    boom = Destruction().explosion(1.2, "street").breaks(word, 1.2)
    street = scenery("old-street", "afternoon").stand(ana, "left", tall=1.5)
    scene.add(*boom.over(street, s.duration, camera))                      # a lit 3D place; with weather too: over(street, dur, camera, sky=storm)
    scene.add(*boom.around(s.duration, sky, house, front=[hero], floor=1500))      # any other scene: between what is behind and what is in front
    boom.sound(design, s.start, s.duration)                                # in sound_design.py

Several things go in one: `Destruction().earthquake(0.5, 2.0).explosion(1.8).fire(2.0)`. The pieces also work alone, in `blasts` and `rubble`. Skill: vf-destruction.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

from vectorframes.animation import Anim, _noise1
from vectorframes.blasts import DUST, METRE, SMOKE, _smooth, explosion, fire, flicker, presence, smoke
from vectorframes.colour import mix
from vectorframes.drawing import glow
from vectorframes.elements import Element, Group, Rect
from vectorframes.places import Camera, Glow, Light, Place, _at, _Eye, _inside, dot, minus, moment, normal
from vectorframes.rubble import CRACK, STONE, Seen, broken, crack, crack_lines, debris, dust_fall, flat_floor
from vectorframes.shaders import Blend, Shader, dissolve
from vectorframes.weather import H, W, _between, _Of, _under, open_floor

KINDS: dict[str, tuple[tuple[str, ...], str]] = {                              # name: what else it answers to, what it is
    "explosion": (("explota", "estallido", "bomba", "blast", "boom"), "a ball of fire that opens, smoke that eats it, dust, stones, cracks and a light that throws shadows"),
    "fire": (("fuego", "incendio", "llamas", "arde", "flames", "burning"), "flames with their smoke, their embers and their light"),
    "smoke": (("humo", "humareda", "humo negro"), "a column of smoke that the wind bends"),
    "debris": (("escombros", "derrumbe", "piedras", "cascotes", "rubble", "collapse"), "stones that fall from above, bounce and stay"),
    "cracks": (("grietas", "grieta", "crack", "rajadura", "fisura"), "cracks that run along the floor or a wall"),
    "earthquake": (("terremoto", "temblor", "sismo", "seismo", "quake"), "the ground shakes, buildings lean, cracks run and grit falls"),
}
WARM = "#ffb45e"
LAMPS = 6                                                                      # the ones that a place paints


def kind_of(name: str) -> str:
    plain = lambda s: s.lower().strip().translate(str.maketrans("áéíóúüñ", "aeiouun")).replace("-", " ").replace("_", " ")
    for k, (others, _) in KINDS.items():
        if plain(name) in (k, *others):
            return k
    raise ValueError(f"no destruction {name!r}: use {', '.join(f'{k} ({o[0]})' for k, (o, _) in KINDS.items())}")


def smoky_light(when: str | Light = "afternoon", much: float = 0.7) -> Light:
    """The light of a moment under the smoke of a great fire, for `scenery(name, light)`: a red sky and a sun that does not arrive. For the day after, or a city that burns."""
    return _under(moment(when), much, "#e6b795", "#a1869a", ("#5b4a5a", "#96665c", "#dd9a68"), ("#7d6470", "#59485a"), "#b98672", lamps=0.6, edge=0.35, cover=0.5)


@dataclass
class _Event:
    kind: str
    at: float | None
    where: Any = None
    more: dict[str, Any] = field(default_factory=dict)
    seat: tuple[float, ...] = ()                                               # in a place, metres (x, z, height of its floor); in a flat scene, px


class Destruction:
    """What is destroyed in a scene, and when. Each method adds something and returns the same object. `where`: in a lit place, the name of one of its spots or (x, z) in metres; in a flat scene, (x, y) in px; None: a good one is chosen.
    Seconds are those of the scene: put them on the word (`s.T("cayó")`)."""

    def __init__(self, *, wind: float = 0.15, seed: int = 1) -> None:
        self.wind, self.seed, self.events = wind, seed, []
        self._breaks: list[tuple[Element, float, dict[str, Any]]] = []
        self._burns: list[tuple[Element, float, dict[str, Any]]] = []

    def _add(self, kind: str, at: float | None, where: Any, **more: Any) -> Destruction:
        self.events.append(_Event(kind, None if at is None else float(at), where, more))
        return self

    # -- what happens
    def explosion(self, at: float = 1.0, where: Any = None, *, size: float = 1.0, stones: int = 14, cracks: bool = True, air: float = 0.0, linger: float = 1.0) -> Destruction:
        """size: 1 is a ball of 1.2 m of radius, a car; 2 a house; 0.5 a computer. stones: how many it throws. cracks: whether the floor breaks. air: metres above the floor (px in a flat scene) for one that does not touch it. linger: how long its smoke stays.
        No more than three in one second: more blinks can hurt people with epilepsy."""
        times = sorted([e.at for e in self.events if e.kind == "explosion"] + [float(at)])
        if any(b - a < 1.0 for a, b in zip(times[:-3], times[3:], strict=True)):
            raise ValueError("more than three explosions in one second: a screen that blinks so fast can hurt people with epilepsy")
        return self._add("explosion", at, where, size=size, stones=stones, cracks=cracks, air=air, linger=linger)

    def fire(self, at: float | None = None, where: Any = None, *, w: float = 1.3, h: float = 1.6, until: float | None = None, smoke: bool = True) -> Destruction:
        """Flames w metres wide and h high (330 px each in a flat scene). at: it catches; None: it was already burning. until: it goes out."""
        return self._add("fire", at, where, w=w, h=h, until=until, smoke=smoke)

    def smoke(self, at: float | None = None, where: Any = None, *, w: float = 0.6, h: float = 4.5, until: float | None = None) -> Destruction:
        """A column of smoke, h metres high."""
        return self._add("smoke", at, where, w=w, h=h, until=until)

    def debris(self, at: float = 1.0, where: Any = None, *, until: float | None = None, n: int = 16, size: float = 0.17, wide: float = 1.7) -> Destruction:
        """Stones that fall from above between `at` and `until`, over `wide` metres to each side."""
        return self._add("debris", at, where, until=at + 1.2 if until is None else until, n=n, size=size, wide=wide)

    def cracks(self, at: float = 1.0, where: Any = None, *, reach: float = 2.4, wall: tuple[float, float] | None = None, along: float | None = None, hot: str | None = None) -> Destruction:
        """Cracks that run `reach` metres along the floor. wall=(x, y): on the wall that is seen at that point of the picture instead. along: degrees, for one long crack. hot: a colour that shines inside ("#ff7a2b", lava)."""
        return self._add("cracks", at, where, reach=reach, wall=wall, along=along, hot=hot)

    def earthquake(self, at: float = 0.5, dur: float = 2.0, *, power: float = 1.0, cracks: bool = True, grit: bool = True, where: Any = None) -> Destruction:
        """The ground shakes for `dur` seconds: the camera trembles and the buildings lean. power: 0.5 a tremor, 1 a strong one, 1.6 the end of the world."""
        return self._add("earthquake", at, where, dur=dur, power=power, cracks=cracks, grit=grit)

    # -- what it does to your things
    def breaks(self, el: Element, at: float, *, crumble: bool | None = None, **kw: Any) -> Destruction:
        """An element of yours (a word, a sign, a logo) breaks into blocks at `at`; do not add it to the scene. If there is an explosion at that moment, it throws them; if not, or with crumble=True, it crumbles and falls. More options in `rubble.broken`."""
        self._breaks.append((el, float(at), {**kw, "crumble": crumble}))
        return self

    def burns(self, el: Element, at: float, *, dur: float = 1.8, h: float = 210) -> Destruction:
        """An element of yours burns from `at` and is gone `dur` seconds later: flames along its top, and an edge of fire that eats it. h: px of the flames. Do not add it to the scene."""
        self._burns.append((el, float(at), {"dur": dur, "h": h}))
        return self

    # -- the shake
    def _force(self, t: float) -> tuple[float, float]:
        """How much the camera trembles because of the explosions and because of the earthquake."""
        blow = quake = 0.0
        for e in self.events:
            if e.kind == "explosion" and t >= e.at:
                blow += e.more["size"] ** 0.7 * math.exp(-4.2 * (t - e.at)) * min(1.0, (t - e.at) * 40)
            elif e.kind == "earthquake":
                quake += self._quake(e, t)
        return min(2.0, blow), min(2.0, quake)

    @staticmethod
    def _quake(e: _Event, t: float) -> float:
        u = t - e.at
        return 0.0 if u <= 0 else e.more["power"] * _smooth(u / 0.35) * (1 - _smooth((u - e.more["dur"]) / 0.9))

    def _tremble(self, i: int, blow: float, quake: float) -> Anim:
        def f(t: float) -> float:
            a, b = self._force(t)
            return blow * a * _noise1(t * 21 + 0.5, self.seed * 19 + i) + quake * b * (_noise1(t * 11 + 0.3, self.seed * 23 + i) + 0.35 * _noise1(t * 23, self.seed * 29 + i))

        return _Of(f, [e.at + 0.03 for e in self.events if e.kind in ("explosion", "earthquake")])

    @property
    def shakes(self) -> bool:
        return any(e.kind in ("explosion", "earthquake") for e in self.events)

    def camera(self, camera: Camera | None = None) -> Camera:
        """Your camera, which now trembles. `over` already does it."""
        c = camera or Camera()
        if not self.shakes:
            return c
        plus = lambda v, a: _Of(lambda t: _at(v, t) + a.value(t))
        return Camera(plus(c.x, self._tremble(1, 0.16, 0.09)), plus(c.y, self._tremble(2, 0.13, 0.055)), c.z, plus(c.turn, self._tremble(3, 1.5, 0.55)), c.zoom)

    def shaken(self, *els: Element, id: str = "shaken", w: float = W, h: float = H) -> Group:
        """Elements of a flat scene that tremble with the ground. `around` already does it. They get a little nearer meanwhile, so that no edge of the picture is uncovered."""
        near = _Of(lambda t: 1 + 0.035 * min(1.0, sum(self._force(t))))
        return Group(id, x=w / 2, y=h / 2, children=[Group(f"{id}_in", x=self._tremble(1, 34, 17), y=self._tremble(2, 28, 12), rotation=self._tremble(3, 1.4, 0.7), children=[Group(f"{id}_o", x=-w / 2, y=-h / 2, children=list(els))]).scale(near)])

    # -- your things
    def _yours(self, floor: float, pushed: Any) -> list[Element]:
        from vectorframes.deform import _box

        out: list[Element] = []
        for k, (el, at, kw) in enumerate(self._breaks):
            kw = dict(kw)
            crumble = kw.pop("crumble")
            near = [e for e in self.events if e.kind == "explosion" and -0.15 <= at - e.at <= 0.6]
            if near and not crumble:
                kw.setdefault("push", pushed(near[0], at))
            kw.setdefault("floor", floor)
            kw.setdefault("shake", 0.0 if near else 0.35)
            out.append(broken(f"{el.id}_broken", el, at, seed=self.seed + k, **kw))
        for k, (el, at, kw) in enumerate(self._burns):
            x0, y0, x1, y1 = _box([el], at)
            dur, wide = kw["dur"], x1 - x0
            eaten = Shader(f"{el.id}_burnt", [el], dissolve(_Of(lambda t, at=at, dur=dur: _smooth((t - at - 0.35) / (dur - 0.2)), [at, at + dur]), scale=90))
            flames = fire(f"{el.id}_fire", line=((x0 + 0.05 * wide, y0 + 0.30 * (y1 - y0)), (x1 - 0.05 * wide, y0 + 0.30 * (y1 - y0))), h=kw["h"], at=at, until=at + dur * 0.5, seed=self.seed + k)
            low = fire(f"{el.id}_low", line=((x0 + 0.1 * wide, y1), (x1 - 0.1 * wide, y1)), h=kw["h"] * 0.55, at=at + 0.15, until=at + dur * 0.5, light=False, sparks=0, seed=self.seed + k + 9)
            out += [eaten, low, flames]
        return out

    # -- a lit place
    def _sit(self, e: _Event, place: Place, base: float, view: Camera) -> tuple[float, float, float]:
        """Where it happens, in the metres of the place, and the height of its floor."""
        if isinstance(e.where, str):
            if e.where not in place.spots:
                raise ValueError(f"no spot {e.where!r} here; there are: {', '.join(place.spots) or 'none'}. Or say (x, z) in metres")
            x, z = place.spots[e.where][:2]
        elif e.where is not None:
            x, z = e.where
            if max(abs(x), abs(z)) > 60:
                raise ValueError(f"where={e.where}: in a lit place it is (x, z) in metres, not px")
            framed = self._framed(place, x, z, view, e.at)
            if not framed or (e.kind != "cracks" and not self._seen(place, x, z)):
                free = [(round(a, 1), round(b, 1)) for a, b in open_floor(place, 30, near=3.5, far=9.0) if self._framed(place, a, b, view, e.at)] if not place.inside else []
                why = "would be hidden: something of the place stands before it" if framed else "would be outside the picture"
                raise ValueError(f"the {e.kind} at {(x, z)} {why}. " + (f"The floor is seen, for example, at {', '.join(map(str, free[:4]))}" if free else ("Bring it nearer, with less z" if framed else "Bring it to the middle, with x nearer to 0")))
        else:                                                                  # behind the characters, or as far as the place lets it be seen
            sp = place.space
            way = -1 if place.figures and _at(place.figures[0].x, 0) * sp.c - _at(place.figures[0].z, 0) * sp.s > 0.05 else 1      # on the side that they leave free
            tries = [(k * sp.s + side * sp.c, k * sp.c - side * sp.s) for k in (base, base - 0.8, base - 1.6, base + 1.2) for side in (1.1 * way, -1.1 * way, 0.0)]
            x, z = next((p for p in tries if self._framed(place, *p, view, e.at) and self._seen(place, *p)), tries[0])
        return x, z, floor_at(place, x, z)

    @staticmethod
    def _framed(place: Place, x: float, z: float, view: Camera, at: float | None) -> bool:
        """Whether the camera has the point inside the picture when it happens, or soon after."""
        y = floor_at(place, x, z)
        for k in range(5):
            eye = _Eye(place.space, view.at((at or 0.0) + 0.5 * k))
            if eye._view((x, 0.0, z))[2] > 0.6 and 0 <= eye.at(x, z, y)[0] <= place.w:
                return True
        return False

    @staticmethod
    def _seen(place: Place, x: float, z: float) -> bool:
        """Whether most of what happens at a point of the floor is seen: a stool may stand before it, a wall may not."""
        y = floor_at(place, x, z)
        return sum(not _between(place, place.eye, (x + a, y + b, z)) for a, b in ((0, 0.4), (0, 0.9), (0, 1.5), (-0.4, 0.9), (0.4, 0.9))) >= 3

    def over(self, place: Place, dur: float, camera: Camera | None = None, *, sky: Any = None, id: str = "place", shadow_fps: float = 8) -> list[Element]:
        """The elements of a scene in a lit 3D place: the place, with its characters already standing, and everything that happens in it. sky: a `Weather` with whose light it was built."""
        cam, sp, li = self.camera(camera), place.space, place.light
        first = (camera or Camera()).at(0.0)
        away = lambda x, z, t=0.0: _Eye(sp, (camera or Camera()).at(t))._view((x, 0.0, z))[2]
        depths = sorted(away(_at(f.x, 0), _at(f.z, 0)) for f in place.figures)
        deep = getattr(place, "deep", None) if place.inside else None
        base = min((depths[-1] if depths else 4.5) + 1.6, (deep or 99) - 0.9)
        sun = -1 if li.sun[0] >= 0 else 1
        tone = lambda cs: tuple(mix(li.lit(c) if i else li.shaded(c), c, 0.25) for i, c in enumerate(cs))
        grey, earth, stone = tone(SMOKE), tone(DUST), tuple(li.lit(c) for c in STONE)
        front: list[Element] = []

        def seat(x: float, z: float, y: float) -> dict[str, Any]:
            def at(t: float, k: int) -> float:
                a, b, m = _Eye(sp, cam.at(t)).at(x, z, y)
                return round((a, b, m / METRE)[k], 4)
            if not self.shakes and not any(isinstance(v, Anim) for v in (cam.x, cam.y, cam.z, cam.turn, cam.zoom)):
                return dict(zip(("x", "y", "scale_x", "scale_y"), (at(0, 0), at(0, 1), at(0, 2), at(0, 2)), strict=True))
            return {"x": _Of(lambda t: at(t, 0)), "y": _Of(lambda t: at(t, 1)), "scale_x": _Of(lambda t: at(t, 2)), "scale_y": _Of(lambda t: at(t, 2))}

        def floor(x: float, z: float, y: float) -> Seen:
            """The metres around a point, along the directions of the camera: to the right, up and away."""
            def seen(a: float, b: float, c: float, t: float) -> tuple[float, float, float]:
                eye = _Eye(sp, cam.at(t))
                p = (x + a * sp.c + c * sp.s, z - a * sp.s + c * sp.c)
                if eye._view((p[0], 0.0, p[1]))[2] < 0.6:                       # it flew past the camera
                    return -9999.0, 9999.0, 1.0
                return eye.at(*p, y + b)
            return seen

        def light(x: float, y: float, z: float, level: Anim, size: float) -> None:
            """Two lamps: one above, that throws the shadows of what stands around, and one that looks at what is behind."""
            free = LAMPS - sum(k.level is not None for k in place.lamps)
            if free < 1:
                return
            reach = 6.5 * size ** 0.6 + 2
            place.lamp(x, y + 2.0 * size ** 0.5, z - 0.3, WARM, reach=reach, power=1.15, always=True, level=level)
            if free > 1 and len(place.lamps) < LAMPS:
                place.lamp(x, y + 0.9, z - 0.9 * size, "#ff9a4a", reach=reach * 1.25, power=0.9, aim=(sp.s, 0.12, sp.c), always=True, level=level)

        def fly(name: str, e: _Event, x: float, z: float, y: float, far: float, group: list[Element], **kw: Any) -> None:
            """Stones: those that end before the characters go over them, the others with the rest."""
            line = min([far, *depths]) - 0.15
            mine = lambda p: far + p[2] < line
            for tag, keep, where in (("", lambda p: not mine(p), group), ("n", mine, front)):
                where.append(debris(f"{name}{tag}", seen=floor(x, z, y), colors=stone, dust=earth, sun=sun, keep=keep, near=min(1.0, max(0.2, (far - 1.6) / 4)), seed=self.seed + len(name), **kw))

        for i, e in enumerate(self.events):
            x, z, y = self._sit(e, place, base, camera or Camera())
            e.seat = (x, z, y)
            far, name, m = away(x, z), f"{id}_d{i}", e.more
            if far < 1.0:
                raise ValueError(f"the {e.kind} at {(x, z)} is behind the camera or on it: give it more z")
            group: list[Element] = []
            tilt = max(0.05, min(0.6, (sp.eye + first[1] - y) / far))            # how flat the floor is seen from here
            if e.kind == "explosion":
                k, up = m["size"], m["air"]
                group.append(explosion(f"{name}_boom", e.at, size=k, air=up > 0, linger=m["linger"], tones=grey, dust=earth, flat=tilt, wind=self.wind, sun=sun, seed=self.seed + i, **seat(x, z, y + up)))
                if m["stones"]:
                    fly(f"{name}_st", e, x, z, y, far, group, at=e.at, n=m["stones"], size=0.13 * k ** 0.5, power=k ** 0.5, heart=0.4 + up)
                light(x, y + up, z, _Of(lambda t, at=e.at: 0.0 if t < at else math.exp(-2.1 * (t - at)) * (0.85 + 0.15 * _noise1(t * 14, 3)), [e.at, e.at + 0.03]), k)
                if m["cracks"] and up < 0.6 * k:
                    self._floor_crack(place, x, z, e.at + 0.02, 1.9 * k, seed=self.seed + i)
                    self._scorch(place, x, z, e.at + 0.06, 0.85 * k)
            elif e.kind in ("fire", "smoke"):
                if e.kind == "smoke" or m["smoke"]:
                    w, h = (m["w"], m["h"]) if e.kind == "smoke" else (0.42 * m["w"], 2.9 * m["h"])
                    group.append(smoke(f"{name}_smoke", w=w * METRE, h=h * METRE, wind=self.wind + 0.1, at=e.at, until=m["until"], tones=grey, hot="#ff8a2b" if e.kind == "fire" else None, sun=sun, seed=self.seed + i, **seat(x, z, y)))
                if e.kind == "fire":
                    group.append(fire(f"{name}_fire", w=m["w"] * METRE, h=m["h"] * METRE, at=e.at, until=m["until"], wind=self.wind * 0.5, seed=self.seed + i, **seat(x, z, y)))
                    light(x, y, z, flicker(self.seed + i, 0.7, presence(e.at, m["until"])), 0.75 * m["h"] / 1.6)
                    self._scorch(place, x, z, 0.0 if e.at is None else e.at + 0.5, 0.5 * m["w"])
            elif e.kind == "debris":
                fly(f"{name}_st", e, x, z, y, far, group, at=e.at, until=m["until"], fall=True, n=m["n"], size=m["size"], wide=m["wide"], height=(deep and 3.0) or 6.0)
            elif e.kind == "cracks":
                if m["wall"]:
                    self._wall_crack(place, m["wall"], e.at, m["reach"], m["hot"], m["along"], seed=self.seed + i)
                else:
                    self._floor_crack(place, x, z, e.at, m["reach"], m["hot"], m["along"], seed=self.seed + i)
            elif e.kind == "earthquake":
                if m["cracks"]:
                    self._floor_crack(place, x, z - 0.6, e.at + 0.35, 2.6 * m["power"] ** 0.5, dur=0.8, seed=self.seed + i)
                if m["grit"]:
                    front.append(dust_fall(f"{name}_grit", e.at + 0.2, e.at + m["dur"], w=place.w, h=sp.horizon * 1.25, color=earth[2], seed=self.seed + i))
            if group:
                place.amid(far, group)
        quakes = [e for e in self.events if e.kind == "earthquake"]
        if quakes:
            place.sway = _Of(lambda t: sum(self._quake(e, t) for e in quakes) * 0.042 * (math.sin(8.6 * t) + 0.45 * math.sin(14.3 * t + 1)))
        pushed = lambda e, t: _Eye(sp, cam.at(t)).at(e.seat[0], e.seat[1], e.seat[2] + e.more["air"])[:2]
        flash = self._flash(f"{id}_flash", place.w, place.h, pushed)
        whole = sky.over(place, dur, cam, id=id, shadow_fps=shadow_fps) if sky is not None else [place.element(id, dur, cam, shadow_fps=shadow_fps)]
        near = sp.horizon + sp.f * sp.eye / max(2.2, (min(depths) if depths else 3.4) - 0.7)      # the blocks of a word end before the feet of the characters
        return [*whole, *front, *flash, *self._yours(min(near, place.h * 0.93), pushed)]

    def _floor_crack(self, place: Place, x: float, z: float, at: float, reach: float, hot: str | None = None, along: float | None = None, dur: float = 0.3, seed: int = 1) -> None:
        """The crack is part of the floor: the light and the shadows of the place fall on it, and the characters stand over it."""
        sp = place.space

        def lay(q: Sequence[tuple[float, float]], k: float) -> list[tuple[float, float, float]] | None:
            pts = [(x + a * sp.c + b * sp.s, z - a * sp.s + b * sp.c) for a, b in q]
            top = floor_at(place, sum(p[0] for p in pts) / 4, sum(p[1] for p in pts) / 4)
            return [(a, top + 0.012 + k, b) for a, b in pts]

        _sheets(place, crack_lines(reach, arms=6, along=along, wide=0.085 * reach ** 0.6, seed=seed), lay, at, dur, hot)

    def _wall_crack(self, place: Place, point: tuple[float, float], at: float, reach: float, hot: str | None, along: float | None, seed: int) -> None:
        found = wall_at(place, *point)
        if found is None:
            raise ValueError(f"no wall is seen at {point}: give a point of the picture, in px, over a wall")
        sheet, p, n = found
        flat = math.hypot(n[0], n[2])
        u = (-n[2] / flat, 0.0, n[0] / flat) if flat > 1e-6 else (1.0, 0.0, 0.0)
        v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])

        def lay(q: Sequence[tuple[float, float]], k: float) -> list[tuple[float, float, float]] | None:
            pts = [tuple(p[c] + u[c] * a + v[c] * b for c in range(3)) for a, b in q]
            if not all(any(_inside(w, body, n) for body, _ in sheet.body) for w in pts):      # it ends where the wall ends
                return None
            return [tuple(w[c] + n[c] * (0.012 + k) for c in range(3)) for w in pts]

        _sheets(place, crack_lines(reach, arms=5, along=along, wide=0.05 * reach ** 0.6, seed=seed), lay, at, 0.35, hot)

    def _scorch(self, place: Place, x: float, z: float, at: float, r: float) -> None:
        """The floor stays burnt."""
        q = random.Random(self.seed)
        top = floor_at(place, x, z) + 0.006
        ring = lambda k, y: [(x + math.cos(math.tau * i / 22) * r * k * q.uniform(0.8, 1.15), top + y, z + math.sin(math.tau * i / 22) * r * k * q.uniform(0.8, 1.15)) for i in range(22)]
        place.add((ring(1.0, 0.0), "#6b5b5c"), born=at)
        place.add((ring(0.62, 0.003), "#4a3f47"), born=at)

    def _flash(self, id: str, w: float, h: float, where: Any) -> list[Element]:
        """The light of each explosion on everything, once, warm and short."""
        out: list[Element] = []
        for k, e in enumerate(v for v in self.events if v.kind == "explosion"):
            x, y = where(e, e.at)
            on = _Of(lambda t, at=e.at, s=e.more["size"]: 0.0 if t < at else min(0.75, 0.55 * s ** 0.5) * math.exp(-6.5 * (t - at)), [e.at, e.at + 0.01, e.at + 0.6])
            out.append(Blend(f"{id}{k}", [Group(f"{id}{k}o", opacity=on, children=[Rect(f"{id}{k}r", x=w / 2, y=h / 2, w=w * 1.2, h=h * 1.2, fill="#7a4a22"), glow(f"{id}{k}g", 1150, "#ffcf86", x=x, y=y, strength=0.9)])], "screen"))      # the opacity goes inside: outside, it would undo the blend
        return out

    # -- any other scene
    def around(self, dur: float, *things: Element, front: Sequence[Element] = (), floor: float = 1500, bottom: float | None = None, id: str = "d", w: float = W, h: float = H) -> list[Element]:
        """The elements of a flat scene: your things, what happens, and those of `front` before it; all of it trembles. floor: y at which the ground begins. bottom: y at which stones and blocks stay."""
        low = floor + (h - floor) * 0.45 if bottom is None else bottom
        mid: list[Element] = []
        lamp: list[Element] = []
        put = lambda e: e.where if e.where is not None else (w * (0.5 if e.kind in ("explosion", "earthquake", "debris") else 0.68), floor + (h - floor) * 0.22)
        for i, e in enumerate(self.events):
            x, y = put(e)
            e.seat, name, m, seed = (x, y), f"{id}{i}", e.more, self.seed + i
            if isinstance(e.where, str) or max(abs(x), abs(y)) < 30:
                raise ValueError(f"where={e.where!r}: in a flat scene it is (x, y) in px")
            if e.kind == "explosion":
                k = m["size"]
                if m["cracks"] and not m["air"]:
                    mid.append(crack(f"{name}_crack", e.at, reach=1.9 * k, seen=flat_floor(x, y), lip=None, seed=seed))
                mid.append(explosion(f"{name}_boom", e.at, size=k, air=m["air"] > 0, linger=m["linger"], wind=self.wind, seed=seed, x=x, y=y - m["air"]))
                if m["stones"]:
                    mid.append(debris(f"{name}_st", e.at, seen=flat_floor(x, y), n=m["stones"], size=0.14 * k ** 0.5, power=k ** 0.5, heart=0.4 + m["air"] / METRE, seed=seed))
            elif e.kind in ("fire", "smoke"):
                if e.kind == "smoke" or m["smoke"]:
                    a, b = (m["w"], m["h"]) if e.kind == "smoke" else (0.42 * m["w"], 2.9 * m["h"])
                    mid.append(smoke(f"{name}_smoke", w=a * METRE, h=b * METRE, wind=self.wind + 0.1, at=e.at, until=m["until"], hot="#ff8a2b" if e.kind == "fire" else None, seed=seed, x=x, y=y))
                if e.kind == "fire":
                    mid.append(fire(f"{name}_fire", w=m["w"] * METRE, h=m["h"] * METRE, at=e.at, until=m["until"], wind=self.wind * 0.5, seed=seed, x=x, y=y))
                    halo = glow(f"{name}_halo", 1000, "#a8501c", x=x, y=y - 0.4 * m["h"] * METRE, strength=0.6)
                    lamp.append(Blend(f"{name}_light", [Group(f"{name}_lit", opacity=flicker(seed, 0.6, presence(e.at, m["until"])), children=[halo])], "screen"))
            elif e.kind == "debris":
                mid.append(debris(f"{name}_st", e.at, seen=flat_floor(x, y), until=m["until"], fall=True, n=m["n"], size=m["size"], wide=m["wide"], height=(y + 150) / METRE, seed=seed))
            elif e.kind == "cracks":
                mid.append(crack(f"{name}_crack", e.at, reach=m["reach"] * METRE, along=m["along"], hot=m["hot"], seed=seed, x=m["wall"][0], y=m["wall"][1]) if m["wall"] else crack(f"{name}_crack", e.at, reach=m["reach"], along=m["along"], hot=m["hot"], seen=flat_floor(x, y), lip=None, seed=seed))
            elif e.kind == "earthquake":
                if m["cracks"]:
                    mid.append(crack(f"{name}_crack", e.at + 0.35, reach=2.6 * m["power"] ** 0.5, dur=0.8, seen=flat_floor(x, y), lip=None, seed=seed))
                if m["grit"]:
                    lamp.append(dust_fall(f"{name}_grit", e.at + 0.2, e.at + m["dur"], w=w, h=floor * 0.85, seed=seed))
        pushed = lambda e, t: (put(e)[0], put(e)[1] - e.more["air"] - 100)
        all_ = [*things, *mid, *front, *self._yours(low, pushed)]
        return [self.shaken(*all_, id=f"{id}_all", w=w, h=h) if self.shakes else Group(f"{id}_all", children=all_), *lamp, *self._flash(f"{id}_flash", w, h, pushed)]

    def sound(self, design: Any, start: float = 0.0, dur: float | None = None, *, gain: float = 1.0) -> None:
        """Its sound in a `SoundDesign`: explosions, fire, the rumble of the ground, stones, what breaks and what burns."""
        from vectorframes.destruction_sound import scene_sound

        scene_sound(self, design, start, dur, gain)


def destruction(kind: str, at: float = 1.0, where: Any = None, *, seed: int = 1, **kw: Any) -> Destruction:
    """One thing by its name in English or Spanish: explosion, fire (fuego, incendio), smoke (humo), debris (escombros), cracks (grietas), earthquake (terremoto)."""
    k, d = kind_of(kind), Destruction(seed=seed)
    return d.earthquake(at, where=where, **kw) if k == "earthquake" else getattr(d, k)(at, where, **kw)


# ----------------------------------------------------------------------------- the floor and the walls of a lit place
def floor_at(place: Place, x: float, z: float) -> float:
    """The height of the floor at a point: the highest flat thing under half a metre, a kerb or a step."""
    best = 0.0
    for s in place.sheets:
        if s.seen and s.move is None and s.born is None:
            for p, _ in s.body:
                if 0.02 < (y := p[0][1]) < 0.45 and y > best and max(q[1] for q in p) - min(q[1] for q in p) < 1e-4 and _inside((x, y, z), p, (0.0, 1.0, 0.0)):
                    best = y
    return best


def wall_at(place: Place, px: float, py: float) -> tuple[Any, tuple[float, float, float], tuple[float, float, float]] | None:
    """The sheet that is seen at a point of the picture, that point in metres, and the direction in which the sheet looks."""
    sp, eye = place.space, place.eye
    right, up = (px - sp.cx) / sp.f, (sp.horizon - py) / sp.f
    ray = (right * sp.c + sp.s, up, sp.c - right * sp.s)
    best, out = 1e9, None
    for s in place.sheets:
        if not s.seen or s.move or s.born is not None:
            continue
        for p, _ in s.body:
            n = normal(p)
            k = dot(n, ray)
            if abs(k) < 1e-6 or not 0.3 < (u := dot(n, minus(p[0], eye)) / k) < best:
                continue
            q = tuple(eye[c] + ray[c] * u for c in range(3))
            if _inside(q, p, n):
                best, out = u, (s, q, n if k < 0 else (-n[0], -n[1], -n[2]))
    return out


def _sheets(place: Place, pieces: Sequence[tuple[float, Sequence[tuple[float, float]]]], lay: Any, at: float, dur: float, hot: str | None) -> None:
    """The pieces of a crack as sheets of the place: those of each thirtieth of a second together, so that it runs."""
    steps: dict[int, list[Any]] = {}
    for when, q in pieces:
        steps.setdefault(round((1 - (1 - when) ** 0.55) * dur * 30), []).append(q)
    thin = lambda q, a, b: [tuple(q[0][c] + (q[3][c] - q[0][c]) * a for c in (0, 1)), tuple(q[1][c] + (q[2][c] - q[1][c]) * a for c in (0, 1)), tuple(q[1][c] + (q[2][c] - q[1][c]) * b for c in (0, 1)), tuple(q[0][c] + (q[3][c] - q[0][c]) * b for c in (0, 1))]
    layers = [(0.0, 1.0, "#8a6f66", 0.0), (0.16, 0.84, CRACK, 0.003)] if not hot else [(0.0, 1.0, CRACK, 0.0), (0.18, 0.82, Glow(hot), 0.003), (0.36, 0.64, Glow(mix(hot, "#fff6d0", 0.65)), 0.006)]
    for n in sorted(steps):
        for a, b, c, up in layers:
            body = [(p, c) for q in steps[n] if (p := lay(thin(q, a, b), up))]
            if body:
                place.add(*body, born=at + n / 30)


__all__ = ["KINDS", "Destruction", "destruction", "floor_at", "kind_of", "smoky_light", "wall_at"]
