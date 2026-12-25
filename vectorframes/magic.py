"""Energy and magic over any scene: portals, auras, points of light, speed lines, and the ways to pass from one place to another. They light the place, stand in its depth, and sound.

    from vectorframes.magic import magic
    m = magic("violet")                                                        # one energy: violet, blue, green, gold, red, pink, dark, or "#38c0ff"
    m.portal((0.9, 6.0), at=0.5).bring(ana, "guest", at=1.3)                   # a door at x, z metres, and somebody who jumps out of it
    m.aura("power", at=2.4, on=ana)                                            # around a character that stands in the place
    m.motes("float").lines("focus", at=2.4, until=3.2, on=ana)
    scene.add(*m.over(scenery("noodle-stall", "night"), s.duration, camera))   # a lit 3D place: with its light on the floor, in front of the far things and behind the near ones
    scene.add(*m.around(s.duration, hills, hero))                              # any other scene, with the positions in px
    m.sound(design, s.start, s.duration)                                       # in sound_design.py

From one scene to the next: `m.portal(..., to=next_elements)`, or `passage("speed" | "sparkle", next_elements, dur)`. The pieces alone are in `energy`. Skill: vf-magic.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Any

from vectorframes import energy
from vectorframes.animation import Anim
from vectorframes.blasts import METRE, _smooth, presence
from vectorframes.colour import mix
from vectorframes.elements import Element, Group, Outline, Path
from vectorframes.energy import RX, RY, Tone, _v, tone
from vectorframes.places import Camera, Place, _Eye
from vectorframes.shaders import Shader, grade, retimed
from vectorframes.weather import H, W, _Of

JUMP = 0.75                                                                    # seconds from the door to the floor


def _spot(place: Place, cam: Camera, x: Any, y: Any, z: Any) -> tuple[Anim, Anim, Anim]:
    """Where a point of a place is seen while the camera moves: x, y, and the scale of a piece of energy.py."""
    def at(t: float) -> tuple[float, float, float]:
        px, py, m = _Eye(place.space, cam.at(t)).at(_v(x, t), _v(z, t), _v(y, t))
        return px, py, m / METRE

    return _Of(lambda t: at(t)[0]), _Of(lambda t: at(t)[1]), _Of(lambda t: at(t)[2])


def _far(place: Place, cam: Camera, x: float, z: float) -> float:
    return _Eye(place.space, cam.at(0.0))._view((x, 0.0, z))[2]


class _Traveller:
    """A character that is not there until it comes out of a door, or that goes into it: `Place.stand` gives it its size and asks for its element."""

    def __init__(self, who: Any, change: Callable[[float], float], times: Sequence[float], tn: Tone, height: float) -> None:
        self.who, self.change, self.times, self.tone, self.height = who, change, times, tn, height
        self.id, self.x, self.y, self.size, self.shadow = who.id, 0.0, 0.0, 1.0, False

    def element(self, dur: float) -> Element:
        w = self.who
        if isinstance(w, Element):
            body = w
        else:
            w.x, w.y, w.size = 0, 0, self.size
            if hasattr(w, "shadow"):
                w.shadow = False
            body = w.element(dur)
        k, h = self.change, self.height * (1.0 if isinstance(w, Element) else self.size)
        light = _Of(lambda t: 1 - _smooth((k(t) - 0.45) / 0.55), self.times)     # made of light until it is whole
        lit = Shader(f"{w.id}_lit", [body], grade(tint=self.tone.core, mix=light), area=(-0.7 * h, -1.4 * h, 1.4 * h, 1.6 * h))
        return Group(f"{w.id}_go", opacity=_Of(lambda t: 1.0 if k(t) > 0.01 else 0.0, self.times), scale_x=_Of(lambda t: 0.12 + 0.88 * _smooth(k(t) * 1.6), self.times), scale_y=_Of(lambda t: 0.12 + 0.88 * _smooth(k(t) * 1.6) + 0.10 * math.sin(math.pi * k(t)), self.times), children=[lit])


@dataclass
class Portal:
    """A door that `Magic.portal` has put. What it does with others: `bring`, `send` (characters), `take`, `give` (words and things in px). Each of them returns the `Magic`."""

    magic: Magic
    id: str
    where: Any
    at: float | None
    until: float | None
    size: float
    tone: Tone
    inside: Any
    to: Sequence[Element] | None
    end: float | None
    dur: float
    walkers: list[tuple[Any, Any, float, float, bool]] = field(default_factory=list)
    flights: list[tuple[Element, float, float, bool]] = field(default_factory=list)
    mouth: Any = None                                                          # where the door that swallows the picture is seen: x, y and its two half sizes

    def _open_at(self, t: float) -> None:
        if (self.at is not None and t < self.at + 0.3) or (self.until is not None and t > self.until):
            raise ValueError(f"the portal {self.id!r} is closed at {t} s: it opens at {self.at} and needs 0.3 s" + (f", and closes at {self.until}" if self.until is not None else ""))

    def bring(self, who: Any, to: Any, at: float = 1.2, *, tall: float = 1.5) -> Magic:
        """A character jumps out of the door at `at` and lands on `to`: a spot of the place, (x, z) metres, or (x, y) px of its feet in a flat scene. It lands 0.75 s later. Do not `stand` it in the place."""
        self._open_at(at)
        self.walkers.append((who, to, float(at), tall, True))
        return self.magic

    def send(self, who: Any, of: Any, at: float = 1.2, *, tall: float = 1.5) -> Magic:
        """A character that stands on `of` jumps into the door at `at` and is gone 0.75 s later."""
        self._open_at(at)
        self.walkers.append((who, of, float(at), tall, False))
        return self.magic

    def take(self, el: Element, at: float, dur: float = 1.0) -> Magic:
        """The door drinks a word, a logo or a card from its place in px, turning. Do not add it to the scene."""
        self._open_at(at + 0.3)
        self.flights.append((_still(el), float(at), dur, False))
        return self.magic

    def give(self, el: Element, at: float, dur: float = 0.8) -> Magic:
        """The same the other way round: it comes out of the door and stays in its place."""
        self._open_at(at)
        self.flights.append((_still(el), float(at), dur, True))
        return self.magic


def _still(el: Element) -> Element:
    if isinstance(el.x, Anim) or isinstance(el.y, Anim):
        raise TypeError(f"{el.id!r} moves by itself: put it in a Group that stands still, Group('box', x=..., y=..., children=[...]), and give the group")
    return el


class Magic:
    """What `magic()` makes. Say what happens, then ask for the elements once: `over` a lit place, or `around` things."""

    def __init__(self, color: str | Tone = "violet", seed: int = 1) -> None:
        self.tone, self.seed = tone(color), seed
        self.portals: list[Portal] = []
        self.auras: list[dict[str, Any]] = []
        self.dusts: list[dict[str, Any]] = []
        self.rushes: list[dict[str, Any]] = []

    def _tone(self, color: Any) -> Tone:
        return self.tone if color is None else tone(color)

    # ------------------------------------------------------------------ what happens
    def portal(self, where: Any = None, at: float | None = 0.4, until: float | None = None, *, size: float = 1.0, inside: Any = None, to: Sequence[Element] | None = None, end: float | None = None, dur: float = 1.1, color: Any = None) -> Portal:
        """A door of energy. where: (x, z) metres in a lit place, a spot of it (the door is 1.1 m behind), or (x, y) px of its foot in a flat scene. size 1: 2.4 m high. at=None: it was already open.
        inside: what is seen through it: the elements of a scene, or a `Place`; None: a whirl. to: the elements of the next scene, seen inside; the door comes towards us until they are the whole picture at `end` (by itself, the end of the scene).
        It returns the `Portal`, for `.bring(ana, "guest", at=1.3)`, `.send`, `.take(word, at=2)` and `.give`."""
        if to is not None and until is not None:
            raise ValueError("a portal that leads `to` the next scene does not close: remove `until`")
        if to is not None and any(p.to is not None for p in self.portals):
            raise ValueError("only one portal can lead to the next scene")
        p = Portal(self, f"portal{len(self.portals)}", where, at, until, size, self._tone(color), inside, to, end, dur)
        self.portals.append(p)
        return p

    def aura(self, kind: str = "power", at: float | None = 0.5, until: float | None = None, *, on: Any = 0, h: float | None = None, w: float | None = None, strength: float = 1.0, color: Any = None) -> Magic:
        """The energy of somebody: "power" (poder), "calm" (calma) or "dark" (oscura). on: the character, as it was given to `stand` or `bring`, or its number in the place; in a flat scene, the character or (x, y) px of its feet, with its height `h`.
        w: px of what is wider than a person (a car, a console). color: by itself, gold for power, blue for calm, black and violet for dark."""
        self.auras.append({"kind": energy.aura_kind(kind), "at": at, "until": until, "on": on, "h": h, "w": w, "strength": strength, "color": color})
        return self

    def motes(self, kind: str = "float", *, at: float | None = None, until: float | None = None, n: int = 60, size: float = 1.0, on: Any = None, color: Any = None) -> Magic:
        """Points of light in all the air: "float", "rise", "fall"; or "swirl" around a character (`on`, the first one by itself)."""
        if kind not in energy.MOTES:
            raise ValueError(f"no motes {kind!r}: use {', '.join(energy.MOTES)}")
        self.dusts.append({"kind": kind, "at": at, "until": until, "n": n, "size": size, "on": on, "color": color})
        return self

    def lines(self, kind: str = "focus", at: float | None = 0.5, until: float | None = None, *, on: Any = None, clear: Any = None, color: str = "#ffffff", dark: str | None = None, strength: Any = 1.0, way: float = 1.0) -> Magic:
        """Speed lines over everything: "focus" (foco), "warp" (hipervelocidad), "run" (correr), "fall" (caída). on: the character, or (x, y) px, that they point to and leave free; by itself the door that leads `to` the next scene, or the middle of the picture. dark: by itself, a deep tone of the energy; "" for none."""
        self.rushes.append({"kind": energy.line_kind(kind), "at": at, "until": until, "on": on, "clear": clear, "color": color, "dark": self.tone.deep if dark is None else dark or None, "strength": strength, "way": way})
        return self

    # ------------------------------------------------------------------ pieces of a scene
    def _world(self, p: Portal, dur: float) -> list[Element]:
        what = p.to if p.to is not None else p.inside
        if what is None:
            return []
        if isinstance(what, Place):
            return [what.element(f"{p.id}w", dur)]
        if isinstance(what, Element):
            return [what]
        end = dur if p.end is None else p.end
        return [retimed(e, lambda t: t - end, "_next") for e in what] if p.to is not None else list(what)      # the next scene reaches its second 0 at the cut

    def _door(self, p: Portal, dur: float, x: Any, y: Any, s: Any, w: float, h: float, floor: bool) -> tuple[Group, Callable[[float], tuple[float, float, float]] | None]:
        """The portal where it is seen (x, y, scale), and, if it swallows the picture, how everything comes towards us: (x, y, scale) of the whole scene."""
        lift = RY * p.size + 0.11 * p.size                                      # metres from the floor to its middle
        if p.to is None:
            return energy.portal(p.id, p.at, p.until, color=p.tone, size=p.size, world=self._world(p, dur), floor=floor, w=w, h=h, seed=self.seed, x=x, y=y).scale(s), None
        end = dur if p.end is None else p.end
        start = end - p.dur
        self_open = 0.0 if p.at is None else p.at + energy.OPENING
        if start < self_open - 0.05:
            raise ValueError(f"the portal has no time to open: it opens at {p.at} and begins to swallow the picture at {start:.2f}; let the scene last longer, or open it before")
        rx, ry = RX * METRE * p.size, RY * METRE * p.size

        def grown(t: float) -> tuple[float, float, float]:
            """Scale of the next scene, half height of the door as a part of that of the picture, and how much its shape has become that of the picture."""
            u, sc = max(0.0, min(1.0, (t - start) / p.dur)), _v(s, t)
            k0, g0 = max(rx * sc * 2 / w, ry * sc * 2 / h) * 1.05, ry * sc * 2 / h
            k = k0 * (1.06 / k0) ** (_smooth(u / 0.80) ** 1.25) if u < 0.80 else 1.06 - 0.06 * _smooth((u - 0.80) / 0.20)       # it grows by the same share in each moment, as what comes near does
            v = _smooth(u / 0.5)
            return k, k * (g0 / k0 + (0.97 - g0 / k0) * v) * (1 + 0.72 * _smooth((u - 0.74) / 0.24)), v

        def zoom(t: float) -> float:
            return grown(t)[1] / (ry * _v(s, t) * 2 / h)

        def whole(t: float) -> tuple[float, float, float]:
            z, u, sc = zoom(t), _smooth((t - start) / (0.78 * p.dur)), _v(s, t)
            px, py = _v(x, t), _v(y, t) - lift * METRE * sc
            return px + (w / 2 - px) * u - z * px, py + (h / 2 - py) * u - z * py, z

        times = (start, start + 0.5 * p.dur, end)
        fit = (h * rx) / (w * ry)                                              # how much wider than the picture the door is

        def mouth(t: float) -> tuple[float, float, float, float]:
            (gx, gy, z), sc = whole(t), _v(s, t)
            return gx + z * _v(x, t), gy + z * (_v(y, t) - lift * METRE * sc), rx * sc * z * (1 + (1 / fit - 1) * grown(t)[2]), ry * sc * z

        p.mouth = lambda i, k=1.0: _Of(lambda t: k * mouth(t)[i], times)
        el = energy.portal(p.id, p.at, None, color=p.tone, size=p.size, world=self._world(p, dur), world_size=_Of(lambda t: grown(t)[0] / (zoom(t) * _v(s, t)), times), sx=_Of(lambda t: 1 + (1 / fit - 1) * grown(t)[2], times), floor=floor, w=w, h=h, seed=self.seed, x=x, y=y).scale(s)
        return el, whole

    def _flights(self, p: Portal, x: Any, y: Any, s: Any) -> list[Element]:
        out: list[Element] = []
        for k, (el, at, dur, comes) in enumerate(p.flights):
            x0, y0 = float(el.x), float(el.y)
            el.x = el.y = 0.0

            def way(t: float, at: float = at, dur: float = dur, comes: bool = comes, x0: float = x0, y0: float = y0) -> tuple[float, float, float, float]:
                """x, y, turn, and how much of it there is."""
                u = max(0.0, min(1.0, (t - at) / dur))
                q = (1 - u) ** 2.2 if comes else _smooth(u) ** 1.5                 # 0 in its place, 1 in the door
                cx, cy = _v(x, t), _v(y, t) - (RY + 0.11) * p.size * METRE * _v(s, t)
                a, d = math.atan2(y0 - cy, x0 - cx) + 2.6 * q, math.hypot(x0 - cx, y0 - cy) * (1 - q)
                shake = 0.0 if comes else 5 * _smooth((t - at + 0.3) / 0.3) * (1 - _smooth(u * 5)) * math.sin(70 * t)
                return cx + math.cos(a) * d + shake, cy + math.sin(a) * d, 200 * q * q * (-1 if x0 < cx else 1), max(0.001, 1 - q ** 1.4)

            marks = (at, at + dur * 0.5, at + dur)
            there = _Of(lambda t, at=at, dur=dur, comes=comes: float(t >= at) if comes else float(t < at + dur * 0.985), marks)
            pick = lambda i, way=way, marks=marks: _Of(lambda t: way(t)[i], marks)
            out.append(Group(f"{p.id}_fly{k}", x=pick(0), y=pick(1), rotation=pick(2), scale_x=pick(3), scale_y=pick(3), opacity=there, children=[el]))
            out.append(energy.burst(f"{p.id}_flyb{k}", at if comes else at + dur * 0.95, color=p.tone, size=0.6 * p.size, n=12, seed=k + 2, x=x, y=_Of(lambda t: _v(y, t) - (RY + 0.11) * p.size * METRE * _v(s, t))).scale(s))
        return out

    @staticmethod
    def _hop(at: float, comes: bool) -> tuple[Callable[[float], float], tuple[float, ...]]:
        """How far from the door, 0 in it and 1 on its place."""
        return (lambda t: max(0.0, min(1.0, (t - at) / JUMP)) if comes else 1 - max(0.0, min(1.0, (t - at) / JUMP))), (at, at + JUMP / 2, at + JUMP)

    # ------------------------------------------------------------------ a whole scene
    def over(self, place: Place, dur: float, camera: Camera | None = None, *, weather: Any = None, id: str = "place", **kw: Any) -> list[Element]:
        """The elements of a scene in a lit 3D place, the place too, with its characters already standing. weather: a `Weather` whose light the place has: `m.over(place, dur, camera, weather=storm)`."""
        cam, w, h = camera or Camera(), float(place.w), float(place.h)
        whole, front, crossing, rush, sp = None, [], [], [], place.space
        for p in self.portals:
            x, z = self._metres(place, p.where, back=1.1)
            swing = _spot(place, cam, x, 0.0, z)
            on = presence(p.at, p.until, 0.45, 0.4)
            beat = _Of(lambda t, on=on, p=p: on.value(t) * (0.86 + 0.10 * math.sin(5.1 * t)) * (1 if p.at is None or t > p.at + 0.35 else 1.0), [k.t for k in on.keys])
            place.lamp(x, 1.5 * p.size, z - 0.12, mix(p.tone.body, p.tone.light, 0.15), reach=5.2 * p.size, power=1.15, aim=(0, -0.62, -0.78), shadows=False, always=True, level=beat)
            place.lamps[0].dyes = 0.35
            el, zoom = self._door(p, dur, *swing, w, h, True)
            whole = zoom or whole
            place.amid(_far(place, cam, x, z), [el])
            for who, spot, at, tall, comes in p.walkers:
                (ex, ez), step = self._metres(place, spot), self._step(place, spot)
                go, times = self._hop(at, comes)
                mid = (0.35 * p.size, z - 0.06)
                place.stand(_Traveller(who, go, times, p.tone, 660), _Of(lambda t, go=go, x=x, ex=ex: x + (ex - x) * go(t), times), _Of(lambda t, go=go, ez=ez, z0=mid[1]: z0 + (ez - z0) * go(t) if go(t) < 1 else ez, times), tall,
                            y=_Of(lambda t, go=go, step=step, y0=mid[0]: y0 + (step - y0) * go(t) + 0.55 * math.sin(math.pi * go(t)), times))
                if min(ez, z) == z:
                    raise ValueError(f"the spot of {who.id!r} is behind the portal: put the portal farther, with a z greater than {ez}")
                place.figures[-1].self_ = who
                place.figures[-1].when = at + JUMP if comes else 0.0
                if comes:                                                      # the floor answers
                    fx, fy, fs = _spot(place, cam, ex, step, ez)
                    crossing.append((ez, energy._ring(f"{p.id}_{who.id}_land", at + JUMP, 1.0 * METRE, 0.26, p.tone.light, 0.5, 0.2, x=fx, y=fy, opacity=0.85).scale(fs), ex))
            front += self._flights(p, *swing)
        for ez, ring, ex in crossing:
            place.amid(_far(place, cam, ex, ez) + 0.05, [ring])
        for i, a in enumerate(self.auras):
            f = self._figure(place, a["on"])
            x, z, y = f.x, f.z, f.y
            sx, sy, ss = _spot(place, cam, x, y, z)
            x0, z0 = _v(f.x, f.when), _v(f.z, f.when)
            tn = tone(a["color"] or energy.AURAS[a["kind"]][1])
            on = presence(a["at"], a["until"], 0.3, 0.5)
            place.lamp(x0, 1.7, z0 - 0.25, mix(tn.body, tn.light, 0.8), reach=4.2 * max(0.7, a["strength"]), power=1.05, aim=(0, -1, 0), shadows=False, always=True, level=_Of(lambda t, on=on: on.value(t) * (0.84 + 0.10 * math.sin(9 * t) + 0.06 * math.sin(17 * t)), [k.t for k in on.keys]))
            place.lamps[0].dyes = 0.35
            tilt = max(0.12, min(0.5, place.space.eye / max(1.0, _far(place, cam, x0, z0))))                     # how flat a ring of the floor is seen from here
            back, near = energy.aura(f"aura{i}", a["kind"], a["at"], a["until"], color=a["color"], h=f.tall * METRE, w=a["w"], strength=a["strength"], flat=tilt, seed=self.seed + i, x=sx, y=sy)
            far = _far(place, cam, _v(x, f.when), _v(z, f.when))
            place.amid(far + 0.03, [back.scale(ss)])
            place.amid(far - 0.03, [near.scale(ss)])
        for i, d in enumerate(self.dusts):
            color = self._tone(d["color"])
            if d["kind"] == "swirl":
                f = self._figure(place, d["on"] if d["on"] is not None else 0)
                far = _far(place, cam, _v(f.x, f.when), _v(f.z, f.when))
                see = lambda x, y, z, t, f=f: self._see(place, cam, _v(f.x, t) + x, _v(f.y, t) + y, _v(f.z, t) + z, t, 1.5)
                for half, by in (("back", 0.05), ("front", -0.05)):
                    place.amid(far + by, [energy.motes(f"motes{i}{half[0]}", "swirl", color=color, n=d["n"], size=d["size"], at=d["at"], until=d["until"], box=((-0.85, 0.85), (1.25 * f.tall, 0.0), (0.6, -0.6)), seen=see, half=half, seed=self.seed + i)])
                continue
            deep = [(2.4, 4.2), (4.2, 7.0), (7.0, 12.0)] if not place.inside else [(1.8, 3.0), (3.0, 4.4)]
            for k, (z0, z1) in enumerate(deep):                                    # each sheet of air at its distance: things of the place pass in front of the far ones
                def see(x: float, y: float, z: float, t: float) -> tuple[float, float, float]:
                    side = x * z * w / sp.f                                        # the box is as wide as what is seen at that distance
                    return self._see(place, cam, side * sp.c + z * sp.s, y * (0.4 + 0.16 * z), z * sp.c - side * sp.s, t, 1.25)

                some = energy.motes(f"motes{i}{k}", d["kind"], color=color, n=max(4, round(d["n"] * (0.26, 0.36, 0.38)[k])), size=d["size"], at=d["at"], until=d["until"], box=((-0.55, 0.55), (4.2, 0.05), (z0, z1)), seen=see, seed=self.seed + 7 * i + k)
                if k:
                    place.amid(z0, [some])
                else:
                    front.append(some)
        for i, q in enumerate(self.rushes):
            x, y, clear = w / 2, h * 0.46, (0.40 * w, 0.30 * h)
            if isinstance(q["on"], tuple):
                x, y = q["on"]
            elif q["on"] is not None:
                f = self._figure(place, q["on"])
                sx, sy, ss = _spot(place, cam, f.x, f.y, f.z)
                x, y = sx, _Of(lambda t, f=f, sy=sy, ss=ss: sy.value(t) - 0.56 * f.tall * METRE * ss.value(t))
                clear = (0.46 * f.tall * METRE * ss.value(0), 0.78 * f.tall * METRE * ss.value(0))
            rush.append(self._rush(i, q, x, y, clear, w, h, dur))
        base = weather.over(place, dur, cam, id=id, **kw) if weather is not None else [place.element(id, dur, cam, **kw)]
        return [*self._closed([*base, *front], whole), *rush]

    def around(self, dur: float, *things: Element, w: float = W, h: float = H) -> list[Element]:
        """The elements of a flat scene: your things, with the magic behind and in front of them. Portals go behind everything but the first of your things that is as large as the picture (the background)."""
        whole, after, wrap, rush = None, [], [], []
        doors: list[Element] = []
        for p in self.portals:
            x, y = p.where if p.where is not None else (w / 2, h * 0.78)
            el, zoom = self._door(p, dur, x, y, 1.0, w, h, True)
            whole = zoom or whole
            doors.append(el)
            for who, spot, at, tall, comes in p.walkers:
                go, times = self._hop(at, comes)
                big = tall * METRE / 660
                y0 = y - 0.35 * p.size * METRE
                body = _Traveller(who, go, times, p.tone, 660)
                body.size = big if not isinstance(who, Element) else 1.0
                wrap.append(Group(f"{p.id}_{who.id}", x=_Of(lambda t, go=go, x=x, ex=spot[0]: x + (ex - x) * go(t), times), y=_Of(lambda t, go=go, y0=y0, ey=spot[1]: y0 + (ey - y0) * go(t) - 0.5 * METRE * math.sin(math.pi * go(t)), times), children=[body.element(dur)]))
                if comes:
                    doors.append(energy._ring(f"{p.id}_{who.id}_land", at + JUMP, METRE, 0.24, p.tone.light, 0.5, 0.2, x=spot[0], y=spot[1], opacity=0.85))
            after += self._flights(p, x, y, 1.0)
        behind = 0
        while behind < len(things) and (b := things[behind]._outer_box()) is not None and b[2] - b[0] >= 0.98 * w and b[3] - b[1] >= 0.9 * h:
            behind += 1
        back, near = [], []
        for i, a in enumerate(self.auras):
            x, y, tall = self._feet(a["on"], a["h"])
            one, two = energy.aura(f"aura{i}", a["kind"], a["at"], a["until"], color=a["color"], h=tall, w=a["w"], strength=a["strength"], seed=self.seed + i, x=x, y=y)
            back.append(one)
            near.append(two)
        for i, d in enumerate(self.dusts):
            kw = {"color": self._tone(d["color"]), "n": d["n"], "size": d["size"], "at": d["at"], "until": d["until"], "seed": self.seed + i}
            if d["kind"] == "swirl":
                x, y, tall = self._feet(d["on"], None)
                box = ((x - 0.42 * tall, x + 0.42 * tall), (y - 1.15 * tall, y), (0, 1))
                back.append(energy.motes(f"motes{i}b", "swirl", box=box, half="back", **kw))
                near.append(energy.motes(f"motes{i}f", "swirl", box=box, half="front", **kw))
            else:
                near.append(energy.motes(f"motes{i}", d["kind"], box=((0, w), (0, h), (0, 1)), **kw))
        for i, q in enumerate(self.rushes):
            x, y, clear = w / 2, h / 2, (0.34 * w, 0.22 * h)
            if q["on"] is not None:
                x, y, tall = q["on"] if isinstance(q["on"], tuple) and len(q["on"]) == 3 else (*q["on"], 0) if isinstance(q["on"], tuple) else self._feet(q["on"], None)
                y, clear = (y - 0.55 * tall, (0.46 * tall, 0.74 * tall)) if tall else (y, clear)
            rush.append(self._rush(i, q, x, y, clear, w, h, dur))
        return [*self._closed([*things[:behind], *doors, *back, *things[behind:], *wrap, *near, *after], whole), *rush]

    # ------------------------------------------------------------------ helpers
    def _rush(self, i: int, q: dict[str, Any], x: Any, y: Any, clear: Any, w: float, h: float, dur: float) -> Group:
        until, door = q["until"], next((p for p in self.portals if p.to is not None), None)
        if door is not None and until is None:                                 # the next scene begins without them
            until = (dur if door.end is None else door.end) - 0.24
        if door is not None and q["on"] is None and q["kind"] in ("focus", "warp"):      # they rush past the door that comes, never over what is seen in it
            x, y, clear = door.mouth(0), door.mouth(1), (door.mouth(2, 1.3), door.mouth(3, 1.22))
        return energy.speed_lines(f"lines{i}", q["kind"], color=q["color"], dark=q["dark"], x=x, y=y, clear=q["clear"] or clear, strength=q["strength"], way=q["way"], at=q["at"], until=until, w=w, h=h, seed=self.seed + i)

    def _closed(self, elements: list[Element], whole: Any) -> list[Element]:
        if whole is None:
            return elements
        p = next(p for p in self.portals if p.to is not None)
        marks = (p.end - p.dur, p.end) if p.end is not None else ()
        get = lambda i: _Of(lambda t: whole(t)[i], marks)
        return [Group("magic_all", x=get(0), y=get(1), scale_x=get(2), scale_y=get(2), children=elements)]

    @staticmethod
    def _see(place: Place, cam: Camera, x: float, y: float, z: float, t: float, size: float) -> tuple[float, float, float]:
        eye = _Eye(place.space, cam.at(t))
        if eye._view((x, y, z))[2] < 0.4:
            return -999.0, -999.0, 0.0
        px, py, m = eye.at(x, z, y)
        return px, py, min(2.2, size * m / 290)

    @staticmethod
    def _metres(place: Place, where: Any, back: float = 0.0) -> tuple[float, float]:
        if where is None:
            where = next(iter(place.spots), None) or (0.0, 5.0)
        if isinstance(where, str):
            if where not in place.spots:
                raise ValueError(f"no spot {where!r} here; there are: {', '.join(place.spots) or 'none'}; or give (x, z) in metres")
            x, z = place.spots[where][:2]
            return x + back * place.space.s, z + back * place.space.c
        x, z = where
        if z > 60 or abs(x) > 60:
            raise ValueError(f"{where} are px: in a lit place, say where in metres (x, z), as (0.8, 6), or the name of a spot: {', '.join(place.spots)}")
        return float(x), float(z)

    @staticmethod
    def _step(place: Place, where: Any) -> float:
        return place.spots[where][2] if isinstance(where, str) and len(place.spots[where]) > 2 else 0.0

    @staticmethod
    def _figure(place: Place, who: Any) -> Any:
        if not place.figures:
            raise ValueError("nobody stands in this place: `place.stand(ana, ...)` or `portal.bring(ana, ...)` first")
        if isinstance(who, int):
            return place.figures[who]
        for f in place.figures:
            if f.who is who or getattr(f.who, "who", None) is who:
                return f
        raise ValueError(f"{getattr(who, 'id', who)!r} does not stand in this place: `place.stand` it before `over`")

    def _feet(self, who: Any, h: float | None) -> tuple[Any, Any, float]:
        """x, y of the feet and height, in px, in a flat scene."""
        for p in self.portals:
            for one, spot, _, tall, _ in p.walkers:
                if one is who or who in (None, 0):
                    return spot[0], spot[1], h or tall * METRE
        if isinstance(who, tuple):
            return who[0], who[1], h or 660.0
        if isinstance(who, Element):
            b = who._outer_box()
            return (b[0] + b[2]) / 2, b[3], h or b[3] - b[1]
        if hasattr(who, "size"):
            return who.x, who.y, h or 660.0 * _v(who.size, 0)
        raise ValueError("in a flat scene, say on whom: on=ana, on=an_element, or on=(x, y) px of its feet with h=its height")

    def sound(self, design: Any, start: float = 0.0, dur: float | None = None, *, gain: float = 1.0) -> None:
        """All its sound in a `SoundDesign`, from `start` for `dur` seconds: the doors, who crosses them, the auras, the lines."""
        from vectorframes.magic_sound import scene_sound

        scene_sound(self, design, start, dur, gain)


def magic(color: str | Tone = "violet", *, seed: int = 1) -> Magic:
    """An energy of one colour, by its name in English or Spanish or as "#38c0ff", ready to be told what to do: `.portal(...)`, `.aura(...)`, `.motes(...)`, `.lines(...)`, and then `.over(place, dur, camera)` or `.around(dur, *things)`."""
    return Magic(color, seed)


# ----------------------------------------------------------------------------- from a scene to the next
PASSAGES = ("speed", "sparkle")


def passage(kind: str, now: Sequence[Element], then: Sequence[Element], dur: float, *, trip: float | None = None, color: str | Tone = "violet", way: int = 1, w: float = W, h: float = H, seed: int = 1) -> list[Element]:
    """The elements of a scene that lasts `dur` and becomes the next one at its end, without a cut: give `now`, its elements, and `then`, those of the next scene, which begins right after.
    "speed": a whip to one side among speed lines (way: 1 the camera goes to the right, -1 to the left). "sparkle": a wave of lights that crosses the picture and leaves the next place behind it. trip: seconds that it takes (0.55 and 1.1). The door is `magic().portal(..., to=...)`."""
    if kind not in PASSAGES:
        raise ValueError(f"no passage {kind!r}: use {', '.join(PASSAGES)}, or magic().portal(..., to=the next elements)")
    trip = trip or {"speed": 0.55, "sparkle": 1.1}[kind]
    if trip >= dur:
        raise ValueError(f"the scene lasts {dur} s and the passage {trip} s: it needs more scene, or a shorter trip")
    tn, start = tone(color), dur - trip
    new = [retimed(e, lambda t: t - dur, "_next") for e in then]
    seen = _Of(lambda t: float(t >= start), (start, start + 0.001))
    if kind == "speed":
        go = lambda t: _smooth(max(0.0, min(1.0, (t - start) / trip))) ** 1.0
        far = w * 1.0
        marks = (start, start + trip / 2, dur)
        fast = _Of(lambda t: math.sin(math.pi * max(0.0, min(1.0, (t - start + 0.06) / (trip + 0.12)))) ** 0.7, marks)
        r = random.Random(seed)
        torn = [((i + r.random()) / 34, r.uniform(0.5, 1.3), r.uniform(-0.5, 0.5), i % 3) for i in range(34 * 3)]

        def seam(k: int) -> Callable[[float], str]:
            """The border between both places, torn into lines: nobody sees where one ends."""
            def draw(t: float) -> str:
                f, x0 = fast.value(t), w / 2 + way * (w / 2 - far * go(t))
                if not start < t < dur or f < 0.03:
                    return energy.NONE
                out = []
                for u, big, off, c in torn:
                    if c == k:
                        y, a, g = h * (u % 1.0), 330 * big * f, 0.021 * h * (1.25 - 0.3 * k)
                        cx = x0 + 60 * off
                        out.append(f"M{cx - a:.0f} {y:.0f}Q{cx:.0f} {y - g:.0f} {cx + a:.0f} {y:.0f}Q{cx:.0f} {y + g:.0f} {cx - a:.0f} {y:.0f}Z")
                return "".join(out) or energy.NONE

            return draw

        return [Group("pass_now", x=_Of(lambda t: -way * far * go(t), marks), children=list(now)), Group("pass_then", x=_Of(lambda t: way * far * (1 - go(t)), marks), opacity=seen, children=[Group("pass_clip", clip=Path("pass_c", d=f"M0 0H{w}V{h}H0Z"), children=new)]),
                *(Path(f"pass_s{k}", d=Outline(seam(k)), fill=c, opacity=o) for k, (c, o) in enumerate(((tn.body, 1.0), (tn.light, 0.9), ("#ffffff", 0.95)))),
                energy.speed_lines("pass_lines", "run", dark=tn.deep, strength=fast, way=-way, clear=1, n=70, w=w, h=h, seed=seed)]
    lean = 0.35

    def front(t: float) -> float:
        """x of the wave at the middle of the picture."""
        u = max(0.0, min(1.0, (t - start) / trip))
        full = w / 2 + lean * h / 2 + 200
        return w / 2 - way * full + way * 2 * full * (u * u * (3 - 2 * u) * 0.6 + 0.4 * u)

    def edge(t: float, y: float, k: float = 0.0) -> float:
        return front(t) - lean * (y - h / 2) + 46 * math.sin(y / 118 + 5 * t) + 22 * math.sin(y / 47 - 8 * t) + k

    def side(k: float) -> Callable[[float], str]:
        def draw(t: float) -> str:
            pts = [(edge(t, y, k), y) for y in (h * j / 60 for j in range(-1, 62))]
            return "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + f"L{w / 2 - way * 3000:.0f} {pts[-1][1]:.0f}L{w / 2 - way * 3000:.0f} {pts[0][1]:.0f}Z"

        return draw

    def band(k0: float, k1: float) -> Callable[[float], str]:
        def draw(t: float) -> str:
            ys = [h * j / 60 for j in range(-1, 62)]
            return "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in [*((edge(t, y, k0), y) for y in ys), *((edge(t, y, k1 * (0.6 + 0.4 * math.sin(y / 80 + 3 * t))), y) for y in ys[::-1])]) + "Z"

        return draw

    lots = [(energy._hash(i, seed), energy._hash(i, seed, 3), energy._hash(i, seed, 5), energy._hash(i, seed, 7)) for i in range(210)]

    def dust(star: bool) -> Callable[[float], str]:
        def draw(t: float) -> str:
            out = []
            for a, b, c, d in lots:
                if (d < 0.45) != star:
                    continue
                y = h * ((a + 0.12 * (t - start) * (0.5 - c)) % 1.0)
                off = (b - 0.5) * abs(b - 0.5) * 4 * 300                         # more of them at the edge
                s = (58 if star else 15) * (0.35 + c) * (0.55 + 0.45 * math.sin(11 * t + 9 * d)) * (1 - abs(off) / 420)
                out.append(energy._star(edge(t, y, off), y, s) if star else energy._dot(edge(t, y, off), y, s))
            return "".join(out) or energy.NONE

        return draw

    return [*now, Group("pass_then", opacity=seen, mask=Path("pass_m", d=Outline(side(0.0)), fill="#ffffff"), children=new),
            Group("pass_light", opacity=seen, children=[Path("pass_b0", d=Outline(band(-way * 170, way * 40)), fill=tn.body, opacity=0.24), Path("pass_b1", d=Outline(band(-way * 60, way * 26)), fill=tn.light, opacity=0.42), Path("pass_b2", d=Outline(band(-way * 14, way * 12)), fill=tn.core),
                                                     Path("pass_d", d=Outline(dust(False)), fill=tn.light), Path("pass_s", d=Outline(dust(True)), fill=tn.core)])]


__all__ = ["JUMP", "PASSAGES", "Magic", "Portal", "magic", "passage"]
