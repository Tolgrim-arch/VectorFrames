"""The great events of the sky and the ground, for the first seconds of a video: an eclipse, zero gravity, a meteorite, a volcano, a tsunami. They work as the weather: each one brings its light, changes it while you look, and sounds.

    from vectorframes.spectacle import spectacle
    dark = spectacle("eclipse", "noon", at=1.6)                            # at: the second at which it happens
    town = scenery("desert", dark.light).stand(ana, "sand", tall=1.5)
    scene.add(*dark.over(town, s.duration, camera))                        # a lit 3D place
    scene.add(*dark.around(s.duration, hero, floor=1500))                  # any other scene
    dark.sound(design, s.start, s.duration)                                # in sound_design.py

Here: what they have in common, the change of light in the middle of a scene (`dissolve`, also good for a day that becomes night) and the eclipse. The others: zerogravity.py, meteor.py, volcano.py, tsunami.py. Skill: vf-spectacle.
"""

from __future__ import annotations

import copy
import importlib
import math
import random
from collections.abc import Callable, Sequence
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, _noise1
from vectorframes.colour import mix
from vectorframes.drawing import blob
from vectorframes.elements import Element, Gradient, Group, Path, Rect
from vectorframes.pathmath import place as put
from vectorframes.places import CLOUDS, MOMENTS, Camera, Figure, Light, Place, _at, _Layer, moment
from vectorframes.shaders import Effect, Shader
from vectorframes.weather import H, W, _gaps, _Of
from vectorframes.weather_dry import _smooth, sun

TAU = math.tau


# ----------------------------------------------------------------------------- a light that changes
def _twin(who: Any, tag: str) -> Any:
    """The same character or element with other ids, for the second time that it is drawn."""
    who = copy.deepcopy(who)
    if isinstance(who, Element):
        for e in who.iter():
            e.id = f"{e.id}{tag}"
    else:
        who.id = f"{who.id}{tag}"
    return who


def relit(place: Place, light: Light, tag: str = "_b") -> Place:
    """The same place, with its characters and what you added to it, under another light. One of `scenery` is built again, so its windows and lamps turn on; one of your own keeps its paint and changes its sun and its shade."""
    twin = None
    if place.again:
        build, sheets, pieces, lamps, things = place.again
        twin = build(light)
        base = len(twin.pieces)
        for s in place.sheets[sheets:]:
            twin.sheets.append(copy.copy(s) if s.piece is None else copy.copy(s).__class__(**{**s.__dict__, "piece": s.piece - pieces + base}))
        first = len(twin.sheets) - len(place.sheets) + sheets - sheets
        twin.pieces += [(n, (a + first, b + first)) for n, (a, b) in place.pieces[pieces:]]
        if base == pieces:
            twin.loose = dict(place.loose)
        more = [k for k in place.lamps if k.level is not None or k in place.lamps[lamps:]]
        twin.lamps = [*[k for k in more if k.level is not None], *twin.lamps, *[k for k in more if k.level is None]]
        extra = place.things[things:]
    else:
        twin, extra = copy.copy(place), place.things
        old = place.light
        twin.light = light.but(sun=old.sun) if place.inside else light
        twin.sun = twin.light.sun if not place.inside else place.sun
        twin.sun = tuple(v / math.sqrt(sum(q * q for q in twin.sun)) for v in twin.sun)
    twin.__dict__.pop("_sil", None)
    twin.things = [*(twin.things if place.again else []), *((far, [_twin(e, tag) for e in els], k) for far, els, k in extra)]
    twin.figures = [Figure(_twin(f.who, tag), f.x, f.z, f.tall, f.height, f.casts, f.y, f.tint, roll=f.roll) for f in place.figures]
    twin.sway, twin.clouds, twin.water = place.sway, place.clouds, place.water
    return twin


def dissolve(first: Element, second: Element, k: Callable[[float], float], dur: float) -> list[Element]:
    """Two pictures of the same thing under two lights, one over the other: k(t) goes from 0, only the first, to 1, only the second. A picture that is not seen is not painted.

        dusk, night = scenery("cafe", "afternoon"), scenery("cafe", "night")
        scene.add(*dissolve(dusk.element("a", D, cam), night.element("b", D, cam), lambda t: t / D, D))         # it gets dark while you look"""
    k_ = lambda t: max(0.0, min(1.0, k(t)))
    ts = [i * dur / 240 for i in range(241)]
    for el, off in ((first, lambda t: k_(t) >= 0.999), (second, lambda t: k_(t) <= 0.001)):
        when = next((t for t in ts if not off(t)), 0.0)
        for e in el.iter():
            if isinstance(e, _Layer):
                e.hidden, e.shown_at = (lambda t, off=off, when=when: off(t) and not off(when)), when
    return [Group(f"{first.id}_day", children=[first], opacity=_Of(lambda t: 0.0 if k_(t) >= 0.999 else 1.0)), Group(f"{second.id}_dusk", children=[second], opacity=_Of(k_))]


# ----------------------------------------------------------------------------- what all of them share
class Spectacle:
    """An event at the second `at`. Make it with `spectacle(...)`. `light` is the light of the place when the scene begins; `later`, the one that it has when the event is at its height, or None."""

    kind = ""
    at_by_default = 1.5
    clear = False                                                              # the sky needs the middle of the picture without the clouds of a fine day

    def __init__(self, when: str | Light = "morning", *, at: float | None = None, seed: int = 1) -> None:
        self.when, self.at, self.seed = moment(when), self.at_by_default if at is None else float(at), seed
        if self.at < 0:
            raise ValueError("at: the second of the scene at which it happens, 0 or more")
        self.light, self.later = self.when, None
        self.indoors = False
        self.w, self.h, self.horizon = float(W), float(H), 1165.0

    # -- what each one fills in
    def change(self, t: float) -> float:
        """How much of the second light there is at t."""
        return 0.0

    def prepare(self, place: Place, dur: float) -> None:
        """Before the place is drawn: what comes off, lamps, characters that rise."""

    def back(self, dur: float, id: str, second: bool) -> list[Element]:
        """Over the sky and behind all that is built. second: for the second light."""
        return []

    def amid(self, place: Place, dur: float, id: str, second: bool) -> list[tuple[float, list[Element]]]:
        """(metres, elements): what stands at a distance, so that nearer things cover it."""
        return []

    def front(self, dur: float, id: str) -> list[Element]:
        """Over everything."""
        return []

    def view(self, cam: Camera, dur: float) -> Camera:
        """The camera, shaken if the ground is."""
        return cam

    # -- a whole scene
    def over(self, place: Place, dur: float, camera: Camera | None = None, *, id: str = "place", shadow_fps: float = 8) -> list[Element]:
        """The elements of a scene: a lit 3D place, built with `self.light` and with its characters standing, and everything that happens. In a room it is seen through the windows."""
        if place.light.key != self.light.key and not place.inside:
            raise ValueError(f"the place has another light: build it with the one of the event, scenery('...', e.light), where e = spectacle({self.kind!r}, ...)")
        cam, sp = self.view(camera or Camera(), dur), place.space
        self.indoors, self.w, self.h, self.horizon, self.space = bool(place.inside), float(place.w), float(place.h), sp.horizon, sp
        self.gaps = [self.w * 0.5] if place.inside else _gaps(place) or [self.w * 0.5]
        if self.clear:
            place.clouds = []
        self.prepare(place, dur)
        turning = _Of(lambda t: -math.tan(math.radians(cam.at(t)[3])) * sp.f) if isinstance(cam.turn, Anim) else 0.0
        behind_a_window = getattr(place, "deep", 4.6) + 0.35

        def whole(p: Place, tag: str, second: bool) -> Element:
            back = self.back(dur, f"{id}{tag}_b", second)
            if place.inside:
                return p.element(f"{id}{tag}", dur, cam, shadow_fps=shadow_fps, within=[(behind_a_window, back), *self.amid(p, dur, f"{id}{tag}_m", second)] if back else self.amid(p, dur, f"{id}{tag}_m", second))
            return p.element(f"{id}{tag}", dur, cam, shadow_fps=shadow_fps, behind=[Group(f"{id}{tag}_turn", x=turning, children=back)] if back else [], within=self.amid(p, dur, f"{id}{tag}_m", second))

        if self.later is None:
            return [whole(place, "", False), *self.front(dur, f"{id}_f")]
        twin = relit(place, self.later)
        return [*dissolve(whole(place, "", False), whole(twin, "2", True), self.change, dur), *self.front(dur, f"{id}_f")]

    def around(self, dur: float, *things: Element, floor: float = 1400, horizon: float | None = None, id: str = "e", w: float = W, h: float = H) -> list[Element]:
        """The elements of a flat scene: the sky of the event, your things with its light on them, and what passes in front. floor: y at which the ground begins; horizon: where the sky ends, a little above."""
        self.w, self.h, self.horizon, self.gaps, self.space, self.indoors = float(w), float(h), floor - 90 if horizon is None else horizon, [w * 0.5], None, False

        def sky(light: Light, tag: str, second: bool) -> Element:
            p = Place(light, width=round(w), height=round(h), horizon=self.horizon)
            p.clouds = [] if self.clear else CLOUDS[:2]
            return Group(f"{id}{tag}_sky", children=[*p.sky(f"{id}{tag}s"), *self.back(dur, f"{id}{tag}_b", second)])

        first = sky(self.light, "", False)
        if self.later is None:
            return [first, *self.flat(things, dur, id), *self.front(dur, f"{id}_f")]
        lit, dark = self.light, self.later                                     # what the change does to a white paper is what it does to your drawing
        tone = colour.mix(dark.key, dark.blue, 0.35)
        times = [min(1.0, (int(tone[i:i + 2], 16) + 8) / (int(lit.key[i:i + 2], 16) + 8)) for i in (1, 3, 5)]

        def shade(b: Any, src: str, t: float) -> str:
            k = self.change(t)
            return b.matrix(src, *(tuple(round(1 + (times[i] - 1) * k, 4) if j == i else 0 for j in range(5)) for i in range(3)), (0, 0, 0, 1, 0), live=True)

        return [*dissolve(first, sky(self.later, "2", True), self.change, dur), Shader(f"{id}_things", self.flat(things, dur, id), Effect(shade), area=(0, 0, w, h)), *self.front(dur, f"{id}_f")]

    def flat(self, things: Sequence[Element], dur: float, id: str) -> list[Element]:
        """Your things in a flat scene. What floats in zero gravity is what you gave to `lift`."""
        return list(things)

    def sound(self, design: Any, start: float = 0.0, dur: float | None = None, *, gain: float = 1.0, indoors: bool | None = None) -> None:
        """Its sound in a `SoundDesign`, from `start` for `dur` seconds. indoors: heard through the walls; by itself when `over` had a room."""
        from vectorframes.spectacle_sound import event_sound

        event_sound(self, design, start, design.duration - start if dur is None else dur, gain, self.indoors if indoors is None else indoors)


# ----------------------------------------------------------------------------- the ground that shakes
def shaken(cam: Camera, force: Callable[[float], float], seed: int = 1, reach: float = 0.05) -> Camera:
    """The same camera held by somebody while the ground moves: force(t) from 0 to 1; reach: metres at 1. It trembles, it does not blink."""
    go = lambda v, k, hz: _Of(lambda t: _at(v, t) + reach * k * force(t) * (_noise1(hz * t, seed + round(10 * k)) + 0.5 * _noise1(2.3 * hz * t + 9, seed + 3)))
    return Camera(go(cam.x, 1.0, 9.0), go(cam.y, 0.8, 10.5), cam.z, cam.turn, cam.zoom)


def rattle(place: Place, force: Callable[[float], float], *, n: int = 18, seed: int = 1) -> None:
    """The things of a place jump and lean where they stand, as much as force(t) says."""
    from vectorframes.zerogravity import ZeroGravity, _solid

    r = random.Random(seed)
    for i, (_, y0, _, *top), _ in ZeroGravity(things=n).choose(place):
        size = max(0.3, top[1] - y0)
        q, hz, big = r.uniform(0, 6), r.uniform(1.5, 2.3), r.uniform(0.6, 1.0) / (0.7 + size)

        def at(t: float, q: float = q, hz: float = hz, big: float = big) -> tuple[float, ...]:
            k = force(t)
            if k < 0.004:
                return 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
            jump = abs(math.sin(math.pi * hz * t + q))
            return 0.02 * k * math.sin(7 * t + q), 0.16 * k * big * jump, 0.0, 5 * k * big * jump * math.sin(3 * t + 2 * q), 7 * k * big * jump * math.sin(2 * t + q), 9 * k * big * jump * math.sin(3.7 * t + q)

        a, b = place.pieces[i][1]
        half = tuple((max(v[c] for s in place.sheets[a:b] for f, _ in s.body for v in f) - min(v[c] for s in place.sheets[a:b] for f, _ in s.body for v in f)) / 2 for c in range(3))
        place.let(i, _solid(at, half), reach=0.6)


# ----------------------------------------------------------------------------- the eclipse
def _spikes(r: random.Random, n: int, inner: float, out: tuple[float, float], fat: float, long: Sequence[float] = ()) -> str:
    """The light around the sun: petals that leave a circle and end in a point, each one of its own length. long: directions, in degrees, where they are much longer."""
    d = []
    for i in range(n):
        a = TAU * (i + r.uniform(-0.3, 0.3)) / n
        far = r.uniform(*out)
        for q in long:
            far *= 1 + 0.95 * max(0.0, math.cos(a - math.radians(q))) ** 14
        half, bend = fat * r.uniform(0.7, 1.3) * TAU / n, r.uniform(-0.10, 0.10)
        p = lambda ang, k: f"{math.cos(ang) * k:.1f} {math.sin(ang) * k:.1f}"
        d.append(f"M{p(a - half, inner * 0.96)}Q{p(a - half * 0.25 + bend * 0.4, inner + (far - inner) * 0.42)} {p(a + bend, far)}Q{p(a + half * 0.25 + bend * 0.4, inner + (far - inner) * 0.42)} {p(a + half, inner * 0.96)}Z")
    return "".join(d)


def _disc(r: float) -> str:
    return f"M{-r:.1f} 0A{r:.1f} {r:.1f} 0 1 1 {r:.1f} 0A{r:.1f} {r:.1f} 0 1 1 {-r:.1f} 0Z"


def _halo(id: str, r: float, color: str, power: float, inner: float = 0.0, **kw: Any) -> Rect:
    """Light in the air that dies slowly, from a circle of `inner` times its radius outwards."""
    stops = [(0, color, power), *((inner + (1 - inner) * u / 6, color, power * (1 - u / 6) ** 2.1) for u in range(7))]
    return Rect(id, w=2 * r, h=2 * r, r=r, fill=Gradient(tuple(stops), radial=True), **kw)


class Eclipse(Spectacle):
    """The moon covers the sun: the light goes down slowly and then all at once, a diamond shines at the edge, the crown opens, stars and lamps come out and the horizon burns all around.
    At night it is the moon that is covered, and turns red. at: the second at which it is dark. last: how long it stays so (None: until the end of the scene). into: seconds that the moon takes to come in."""

    kind = "eclipse"
    at_by_default = 1.8
    clear = True

    def __init__(self, when: str | Light = "noon", *, at: float | None = None, last: float | None = None, into: float = 1.7, size: float = 1.0, x: float | None = None, y: float | None = None, seed: int = 1) -> None:
        super().__init__(when, at=at, seed=seed)
        self.last, self.into, self.size, self.x, self.y = last, into, size, x, y
        if last is not None and last < 1.0:
            raise ValueError("last: at least 1 s in the dark; light that goes and comes back faster is a blink, and a blink hurts people with epilepsy")
        self.red = self.when.name == "night"
        day, night = self.when, MOMENTS["night"]
        if self.red:
            self.light = day.but(key="#a9b6ea", stars=60)
            self.later = day.but(key="#b0687c", blue="#5a3a66", ember="#a04a58", peach="#c88490", veil="#3a1c44", air="#5a2038", aired=0.18, sky=("#170d24", "#3b1a35", "#6b2c3c"), dabs=("#22122e", "#3a1c38", "#5c2a3e"), haze="#56283f", stars=130, lamps=1.0)
        else:
            self.later = night.but(sun=day.sun, key="#7d89bd", blue="#4f5a98", peach="#b09ac4", ember="#a77a9c", sky=("#111638", "#1f2858", "#453f78", "#a8627a", "#f39a62"), dabs=("#1a2148", "#2a3266", "#4b447c", "#a0607c", "#ea935f"), haze="#6a5580", stars=110, lamps=1.0)

    # -- where the two discs are
    def away(self, t: float) -> float:
        """How far the moon is from the sun, in radii: 2 they touch, 0 it is covered. Negative when it leaves by the other side."""
        if t < self.at:
            return 2.3 * (1 - max(-0.6, 1 - (self.at - t) / self.into)) * (1 if t < self.at else 0) * 0.98 + 0.03
        end = math.inf if self.last is None else self.at + self.last
        return 0.03 - 0.06 * min(1.0, (t - self.at) / (self.last or 6.0)) if t <= end else -0.03 - 2.25 * (t - end) / self.into

    def covered(self, t: float) -> float:
        """The part of the sun that is not seen."""
        d = min(2.0, abs(self.away(t))) / 2
        return 1 - (2 / math.pi) * (math.asin(d) + d * math.sqrt(1 - d * d))

    def change(self, t: float) -> float:
        slow = 0.42 * self.covered(t) ** 3.2                                   # the eye gets used to it: nothing seems to change until almost all is gone
        if self.red:
            return _smooth(self.covered(t) * 1.02)
        fast = _smooth((t - self.at + 0.12) / 0.5) * (1.0 if self.last is None else 1 - _smooth((t - self.at - self.last + 0.02) / 0.5))
        return max(slow * (1 - fast) + fast, 0.0)

    def back(self, dur: float, id: str, second: bool) -> list[Element]:
        R = self.w * 0.135 * self.size
        x = self.x if self.x is not None else min(max(self.gaps[0], R * 2.5), self.w - R * 2.5)
        y = self.y if self.y is not None else max(R * 2.2, self.horizon * 0.36)
        self.place = (x, y, R)
        rnd = random.Random(self.seed)
        mx, my = _Of(lambda t: 0.86 * R * self.away(t)), _Of(lambda t: -0.51 * R * self.away(t))
        if self.red:
            return [self._moon(id, x, y, R, second, rnd)]
        left, dark = lambda t: 1 - self.covered(t), lambda t: _smooth((t - self.at + 0.10) / 0.4) * (1.0 if self.last is None else 1 - _smooth((t - self.at - self.last + 0.05) / 0.3))
        # by day, and until it is all covered: a sun that is eaten
        day = Group(f"{id}_day", children=[
            Group(f"{id}_shine", opacity=_Of(lambda t: 0.25 + 0.75 * left(t) ** 0.7), children=[sun(f"{id}_sun", x=x, y=y, r=R, halo=mix(self.light.sky[-1], "#fff0b4", 0.55), color="#fffbe4", flare=False, seed=self.seed)]),
            Path(f"{id}_disc", x=x, y=y, d=_disc(R), fill="#fffbe4"),
            Group(f"{id}_m", x=x, y=y, opacity=_Of(lambda t: _smooth((2.9 - abs(self.away(t))) / 0.7)), children=[
                Path(f"{id}_moon", x=mx, y=my, d=_disc(R * 1.035), fill=mix(self.light.sky[0], "#1b2250", 0.86)),
                Path(f"{id}_mrim", x=_Of(lambda t: mx.value(t) + 0.10 * R), y=_Of(lambda t: my.value(t) - 0.08 * R), d=_disc(R * 0.93), fill=mix(self.light.sky[0], "#2a3368", 0.80))])])
        if not second:
            return [day, *self._diamonds(id, x, y, R)]
        day.opacity = _Of(lambda t: 1.0 - dark(t))
        # the dark: a crown of light around a black disc
        breath = lambda f, a, q=0.0: _Of(lambda t: 1 + a * math.sin(f * t + q))
        soft = self.w / 1080
        g = Group(f"{id}_crown", x=x, y=y, opacity=_Of(dark), children=[
            _halo(f"{id}_h", R * 6.4, "#9fb0ff", 0.36, 0.12), _halo(f"{id}_h2", R * 3.1, "#fff0dc", 0.80, 0.30),
            Path(f"{id}_c1", d=_spikes(rnd, 13, R * 0.9, (2.0 * R, 3.0 * R), 0.95, (-24, 156)), fill="#b9c4ff", opacity=0.42, blur=15 * soft, rotation=_Of(lambda t: 1.6 * t)).scale(breath(0.9, 0.05)),
            Path(f"{id}_c2", d=_spikes(rnd, 19, R * 0.9, (1.6 * R, 2.35 * R), 0.85, (-24, 156)), fill="#fff0d4", opacity=0.55, blur=8 * soft, rotation=_Of(lambda t: -1.2 * t)).scale(breath(1.3, 0.045, 1.0)),
            Path(f"{id}_c3", d=_spikes(rnd, 30, R * 0.9, (1.25 * R, 1.62 * R), 0.95), fill="#ffffff", opacity=0.75, blur=5 * soft, rotation=_Of(lambda t: 0.8 * t)).scale(breath(1.7, 0.03, 2.0)),
            Path(f"{id}_ring", d=blob(R * 1.05, seed=self.seed, n=16, wobble=0.012), fill="#fff1ea")])
        for k, a in enumerate((198, 251, 338)):                                # tongues of fire at the edge: small, pink
            q = math.radians(a)
            g.add(Path(f"{id}_fl{k}", d=put("M-15 6C-13 -12 -8 -22 3 -27C-1 -16 9 -14 13 6Z", math.cos(q) * R * 1.025, math.sin(q) * R * 1.025, a + 90, sx=R / 260, sy=R / 260), fill="#ff6f7d"))
        g.add(Path(f"{id}_black", d=_disc(R * 1.012), fill="#0c0f26"), Path(f"{id}_earth", x=0.10 * R, y=-0.08 * R, d=_disc(R * 0.88), fill="#141935"))
        stars = []
        for k in range(16):                                                    # a few great stars, that twinkle
            a, far, s = TAU * k / 16 + rnd.uniform(-0.2, 0.2), rnd.uniform(3.0, 6.4) * R, rnd.uniform(7, 15) * self.w / 1080
            sx, sy = x + math.cos(a) * far, y + math.sin(a) * far * 0.9
            if -self.w * 0.1 < sx < self.w * 1.1 and 20 < sy < self.horizon * 0.86:
                stars.append(Path(f"{id}_s{k}", x=sx, y=sy, d=f"M0 {-s:.1f}Q{s * .14:.1f} {-s * .14:.1f} {s:.1f} 0Q{s * .14:.1f} {s * .14:.1f} 0 {s:.1f}Q{-s * .14:.1f} {s * .14:.1f} {-s:.1f} 0Q{-s * .14:.1f} {-s * .14:.1f} 0 {-s:.1f}Z", fill="#fff6dc", opacity=_Of(lambda t, k=k: 0.72 + 0.28 * math.sin(3.1 * t + 2.3 * k))))
        return [*stars, day, g, *self._diamonds(id, x, y, R)]

    def _diamonds(self, id: str, x: float, y: float, R: float) -> list[Element]:
        """The last drop of sun at the edge of the moon, and the first one when it comes back."""
        out = []
        for k, (when, side) in enumerate(((self.at, 1), (None if self.last is None else self.at + self.last, -1))):
            if when is None:
                continue
            q = math.radians(-31 + (180 if side > 0 else 0))                   # on the side by which the moon has not arrived yet
            life = lambda t, when=when, side=side: _smooth((t - when + 0.28) / 0.22) * (1 - _smooth((t - when - 0.10) / (0.75 if side > 0 else 0.5)))
            px, py = x + math.cos(q) * R * 1.02, y + math.sin(q) * R * 1.02
            s = R * 1.5
            star = "".join(f"M{-w:.1f} 0Q0 {-w * .2:.1f} 0 {-far:.0f}Q0 {-w * .2:.1f} {w:.1f} 0Q0 {w * .2:.1f} 0 {far:.0f}Q0 {w * .2:.1f} {-w:.1f} 0Z" if up else f"M0 {-w:.1f}Q{w * .2:.1f} 0 {far:.0f} 0Q{w * .2:.1f} 0 0 {w:.1f}Q{-w * .2:.1f} 0 {-far:.0f} 0Q{-w * .2:.1f} 0 0 {-w:.1f}Z" for up, far, w in ((True, s, s * 0.13), (False, s * 1.5, s * 0.13)))
            out.append(Group(f"{id}_d{k}", x=px, y=py, opacity=_Of(life), children=[_halo(f"{id}_d{k}h", R * 2.4, "#fff3d8", 0.95), Path(f"{id}_d{k}s", d=star, fill="#ffffff", rotation=-31), Path(f"{id}_d{k}o", d=_disc(R * 0.17), fill="#ffffff")]).scale(_Of(lambda t, life=life: 0.35 + 0.75 * life(t))))
        return out

    def _moon(self, id: str, x: float, y: float, R: float, second: bool, rnd: random.Random) -> Element:
        """The full moon with its seas; pale, with the shadow of the Earth that comes over it, or red."""
        base, sea, glow_ = ("#d8604a", "#a63c3f", "#ff7a58") if second else ("#fbf3d9", "#d9d0c4", "#cfd8ff")
        seas = "".join(put(blob(a * R, b * R, seed=self.seed + k, n=8, wobble=0.12), u * R, v * R) for k, (u, v, a, b) in enumerate(((-0.36, -0.30, 0.30, 0.24), (0.16, -0.42, 0.22, 0.17), (-0.18, 0.18, 0.20, 0.15), (0.42, 0.06, 0.17, 0.24), (0.10, 0.52, 0.24, 0.13), (-0.58, 0.16, 0.11, 0.15))))
        spots = "".join(put(_disc(a * R), u * R, v * R) for u, v, a in ((0.55, -0.46, 0.05), (-0.06, -0.72, 0.06), (0.62, 0.40, 0.07), (-0.42, 0.62, 0.06), (0.30, 0.26, 0.05)))
        disc = [Path(f"{id}_face", d=_disc(R), fill=base), Path(f"{id}_seas", d=seas, fill=sea, opacity=0.75), Path(f"{id}_spots", d=spots, fill=sea, opacity=0.9)]
        if second:
            disc.append(Path(f"{id}_low", x=0.34 * R, y=0.40 * R, d=f"M{-1.5 * R:.0f} {-1.5 * R:.0f}H{1.5 * R:.0f}V{1.5 * R:.0f}H{-1.5 * R:.0f}Z" + _disc(R * 1.22), rule="evenodd", fill="#7c2434", opacity=0.5))
        else:
            disc.append(Path(f"{id}_shadow", x=_Of(lambda t: 1.72 * R * self.away(t) * 0.62), y=_Of(lambda t: -1.02 * R * self.away(t) * 0.62), d=_disc(R * 1.35), fill="#5a2c46", opacity=0.92))
        return Group(f"{id}_full", x=x, y=y, children=[_halo(f"{id}_mh", R * 4.4, glow_, 0.42, 0.18, opacity=_Of(lambda t: 0.9 + 0.1 * math.sin(1.3 * t))), Group(f"{id}_in", children=disc, clip=Path(f"{id}_cut", d=_disc(R)))])


# ----------------------------------------------------------------------------- by name
KINDS: dict[str, tuple[tuple[str, ...], str, str]] = {                         # name: what else it answers to, what it is, where it is written
    "eclipse": (("eclipse de sol", "eclipse solar", "eclipse de luna", "eclipse lunar", "luna roja", "luna de sangre", "blood moon"), "the moon covers the sun, the crown opens, lamps and stars come out; at night the moon turns red", "spectacle.Eclipse"),
    "zero-gravity": (("gravedad cero", "sin gravedad", "ingravidez", "cero gravedad", "antigravedad", "zero g", "no gravity", "weightless", "weightlessness"), "the furniture, the cars and the people of a place come off the floor and turn in the air, until everything falls", "zerogravity.ZeroGravity"),
    "meteor": (("meteorito", "asteroide", "lluvia de meteoritos", "meteorite", "asteroid", "meteor shower"), "a ball of fire crosses the sky and falls: flash, a wave that shakes the ground, a column of smoke and a burning sky", "meteor.Meteor"),
    "volcano": (("volcan", "erupcion", "erupcion volcanica", "volcan en erupcion", "eruption", "lava"), "a mountain that smokes and bursts: fountain and rivers of lava, stones on fire, a cloud that eats the sky, ash", "volcano.Volcano"),
    "tsunami": (("maremoto", "ola gigante", "gran ola", "giant wave", "tidal wave"), "a wall of water that grows on the horizon, runs through the place and covers the picture", "tsunami.Tsunami"),
}


def kind_of(name: str) -> str:
    plain = lambda s: s.lower().strip().translate(str.maketrans("áéíóúüñ", "aeiouun")).replace("-", " ").replace("_", " ")
    for k, (others, _, _) in KINDS.items():
        if plain(name) in (plain(k), *others):
            return k
    raise ValueError(f"no spectacle {name!r}: use {', '.join(f'{k} ({o[0]})' for k, (o, _, _) in KINDS.items())}")


def spectacle(kind: str, when: str | Light | None = None, *, at: float | None = None, **how: Any) -> Any:
    """An event by its name in English or Spanish at a moment of the day (dawn, morning, noon, afternoon, night). at: the second of the scene at which it happens, on the word. The rest of what each one accepts is in its class: Eclipse, ZeroGravity, Meteor, Volcano, Tsunami."""
    k = kind_of(kind)
    module, name = KINDS[k][2].split(".")
    cls = getattr(importlib.import_module(f"vectorframes.{module}"), name)
    plain = kind.lower()
    if when is None:
        when = "night" if k == "eclipse" and any(q in plain for q in ("luna", "moon")) else getattr(cls, "when_by_default", "noon" if k == "eclipse" else "morning")
    return cls(when, at=at, **how)


__all__ = ["KINDS", "Eclipse", "Spectacle", "dissolve", "kind_of", "relit", "spectacle"]
