"""A camera that flies through a scene made of flat things standing in space: layers, cards with two faces, boxes, solid letters and floors.

    cam = Camera3D("cam")                                                       # the plane z = 0 is the screen; z grows away from the viewer
    cam.layer("sky", sky, z=2600)
    cam.layer("title", Text("t", text="GODOT", size=260), x=540, y=700)
    repo = cam.card("repo", front=[...], back=[...], w=620, h=820, x=540, y=900, z=900)
    cam.box("cart", 300, 380, 60, "#d9553f", x=820, y=1300, z=300, ry=keys((0, 0), (4, 360, "linear")))
    cam.to(0.0, 1.4, z=700, ry=24).whip(2.2, x=600).shake(2.5).to(3.0, 1, look=repo, ry=0)
    scene elements: cam.element(dur)

Positions are those of the frame, so a layer at z = 0 is where it would be without a camera. `x, y, z` of the camera are how far it has travelled; it always turns around what it looks at.
Everything stays vector. What only comes and goes keeps its <text>, strokes and pictures and costs almost nothing; what is seen at an angle is computed for each frame.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from vectorframes import colour
from vectorframes.animation import Anim, Key, _noise1
from vectorframes.deform import Deform, Map, Warp, _turn, at
from vectorframes.elements import Element, Extent, Group, Outline, Path, Rect, Text
from vectorframes.pathmath import Point
from vectorframes.shaders import Effect, Shader, focus, grade, motion_blur

P3 = tuple[float, float, float]
NEAR = 0.05                                                                    # part of the lens closer than which nothing is seen
AXES = ("x", "y", "z", "rx", "ry", "rz", "zoom", "lens")


class _Of(Anim):
    """A value computed from the camera."""

    def __init__(self, fn: Any) -> None:
        super().__init__([])
        self.fn = fn

    def value(self, t: float) -> float:
        return self.fn(t)


class Place:
    """Something that stands in the world: its position is that of its centre. rx tips it back, ry turns it as a door, rz as a wheel. All of them can be `Anim`s."""

    def __init__(self, x: Any = 0.0, y: Any = 0.0, z: Any = 0.0, rx: Any = 0.0, ry: Any = 0.0, rz: Any = 0.0, scale: Any = 1.0, parent: Place | None = None) -> None:
        self.x, self.y, self.z, self.rx, self.ry, self.rz, self.scale, self.parent = x, y, z, rx, ry, rz, scale, parent
        self.sides = 360                                                       # degrees between two faces that can be looked at
        self.last = False                                                      # the floor: always behind everything

    def size(self, t: float) -> float:
        return at(self.scale, t) * (self.parent.size(t) if self.parent else 1.0)

    def turns(self) -> bool:
        return any(isinstance(v, Anim) or abs(v) > 1e-9 for v in (self.rx, self.ry)) or (self.parent is not None and self.parent.turns())

    def world(self, p: P3, t: float) -> P3:
        k = at(self.scale, t)
        X, Y, Z = _turn(at(self.rx, t), at(self.ry, t), at(self.rz, t))(p[0] * k, p[1] * k, p[2] * k)
        q = (X + at(self.x, t), Y + at(self.y, t), Z + at(self.z, t))
        return self.parent.world(q, t) if self.parent else q


class _Plane(Deform):
    """The drawing of one flat face. The group carries place, size and turn, as any other element; what perspective adds goes into the outlines."""

    def __init__(self, id: str, cam: Camera3D, place: Place, children: Sequence[Element], **kw: Any) -> None:
        self.cam, self.place = cam, place
        super().__init__(id, children, Warp(self._residue, True), digits=2, **kw)

    def _residue(self, t: float, box: Extent) -> Map:
        cx, cy, k, turn = self.cam._pose(self.place, t)
        o, ux, uy = (self.cam._view(self.place.world(p, t), t) for p in ((0, 0, 0), (1, 0, 0), (0, 1, 0)))
        ux, uy = tuple(a - b for a, b in zip(ux, o, strict=True)), tuple(a - b for a, b in zip(uy, o, strict=True))
        f, far, (sx, sy) = self.cam.focal(t), self.cam.state("lens", t), self.cam.center
        near, c, s = far * NEAR, math.cos(math.radians(turn)) / k, math.sin(math.radians(turn)) / k

        def go(x: float, y: float) -> Point:
            d = max(near, far + o[2] + ux[2] * x + uy[2] * y)
            dx, dy = sx + f * (o[0] + ux[0] * x + uy[0] * y) / d - cx, sy + f * (o[1] + ux[1] * x + uy[1] * y) / d - cy
            return dx * c + dy * s, dy * c - dx * s

        return go


class _Pile(Group):
    """Things painted from far to near while they change places: each step of the pile shows, by reference, the one that is there at that moment."""

    def __init__(self, id: str, things: list[tuple[Place, Element]], cam: Camera3D) -> None:
        super().__init__(id, children=[e for _, e in things])
        self.places, self.cam = [p for p, _ in things], cam

    def vary(self, t: float) -> dict[str, str]:
        show = self.cam._order(self.places, t)
        return {f"_u{k}_{i}|display": "inline" if now == i else "none" for k, now in enumerate(show) for i in range(len(show))}

    def _shape(self, t: float = 0.0, prefix: str = "") -> str:
        name = f"{prefix}{self.id}"
        kids = "".join(f'<g id="{name}_k{i}">{c.to_svg(t, prefix)}</g>' for i, c in enumerate(self.children))
        return f"<defs>{kids}</defs>" + "".join(f'<use id="{name}{key.split("|")[0]}" href="#{name}_k{key.split("|")[0].rsplit("_", 1)[1]}" display="{v}"/>' for key, v in self.vary(t).items())


class Camera3D:
    """lens: px from the eye to what it looks at. 700 is a wide angle that exaggerates, 1400 natural, 3000 flat.
    fog=("#0b1030", 800, 4000): colour that covers things between those distances. shutter: motion blur, 0 none, 0.5 as a real camera (it makes the render slower)."""

    def __init__(self, id: str = "cam", *, width: float = 1080, height: float = 1920, lens: float = 1300, fog: tuple[str, float, float] | None = None, shutter: float = 0.0) -> None:
        self.id, self.center, self.fog, self.shutter = id, (width / 2, height / 2), fog, shutter
        self.home = (width / 2, height / 2, 0.0)
        self._keys: dict[str, list[Key]] = {a: [Key(0.0, 1.0 if a == "zoom" else lens if a == "lens" else 0.0)] for a in AXES}
        self._anims: dict[str, Anim] = {}
        self._extra: dict[str, list[Any]] = {a: [] for a in AXES}
        self._sharp: list[Key] | None = None
        self._open = 0.0
        self.things: list[tuple[Place, Any]] = []                              # each thing with the function that draws it when the movement is known
        self._cache: dict[float, tuple[float, ...]] = {}

    # -- what is in front of it ------------------------------------------------
    def layer(self, id: str, *children: Element, x: Any = None, y: Any = None, z: Any = 0.0, rx: Any = 0.0, ry: Any = 0.0, rz: Any = 0.0, scale: Any = 1.0, detail: float = 60, tiles: int = 12) -> Place:
        """A flat thing. With `x` and `y`, the children are drawn around (0, 0); without them, they are in the coordinates of the frame."""
        if (x is None) != (y is None):
            raise ValueError(f"{id!r}: give both x and y (children around 0, 0), or neither (children where they are in the frame)")
        cx, cy = self.center
        if x is None:
            children, x, y = (Group(f"{id}_o", x=-cx, y=-cy, children=list(children)),), cx, cy
        place = Place(x, y, z, rx, ry, rz, scale)
        self._add(id, place, lambda: self._face(id, place, list(children), False, detail, tiles))
        return place

    def _face(self, id: str, place: Place, children: list[Element], one_side: bool, detail: float = 60, tiles: int = 12) -> Element:
        still = not place.turns() and not self._extra["rx"] and not self._extra["ry"] and all(abs(k.value) < 1e-9 for a in ("rx", "ry") for k in self._keys[a])
        g = Group(id, children=children) if still else _Plane(id, self, place, children, detail=detail, tiles=tiles)
        g.x, g.y, g.scale_x, g.rotation = (_Of(lambda t, i=i: self._pose(place, t)[i]) for i in range(4))
        g.scale_y = g.scale_x
        g.opacity = _Of(lambda t: self._seen(place, t) * (self._front(place, t) if one_side else 1.0))
        return g

    def _add(self, id: str, place: Place, draw: Any) -> None:
        self.things.append((place, draw))

    def card(self, id: str, front: Sequence[Element], back: Sequence[Element] = (), *, w: float = 600, h: float = 800, r: float = 36, color: str = "#ffffff", color_back: str | None = None,
             x: Any = 540, y: Any = 960, z: Any = 0.0, rx: Any = 0.0, ry: Any = 0.0, rz: Any = 0.0, scale: Any = 1.0) -> Place:
        """A card with two faces: turn it with ry=keys((1, 0), (1.6, 180, "smooth")) and the other side appears, already readable. color=None: only what you draw."""
        place = Place(x, y, z, rx, ry, rz, scale)
        behind = Place(0, 0, 0, 0, 180, 0, 1, place)
        place.sides = 180
        paper = lambda k, c: [Rect(f"{id}_{k}p", w=w, h=h, r=r, fill=c)] if c else []
        self._add(id, place, lambda: Group(id, children=[self._face(f"{id}_b", behind, [*paper("b", color_back or color), *back], True), self._face(f"{id}_f", place, [*paper("f", color), *front], True)]))
        return place

    def box(self, id: str, w: float, h: float, d: float, color: str = "#d9553f", faces: dict[str, Sequence[Element]] | None = None, *, x: Any = 540, y: Any = 960, z: Any = 0.0, rx: Any = 0.0, ry: Any = 0.0,
            rz: Any = 0.0, scale: Any = 1.0, r: float = 0) -> Place:
        """A solid with six faces lit from above on the left. faces: {"front": [elements around 0, 0], "right": ..., "left", "back", "top", "bottom"}: a console, a cartridge, a parcel, a dice."""
        place, faces, kids = Place(x, y, z, rx, ry, rz, scale), dict(faces or {}), []
        place.sides = 90
        half = 0.5                                                             # px more on each side, or the background is seen through the edges
        sides = {"front": (0, 0, -d / 2, 0, 0, w, h, color), "back": (0, 0, d / 2, 0, 180, w, h, colour.shadow(color, 0.5)), "left": (-w / 2, 0, 0, 0, -90, d, h, colour.light(color, 0.22)),
                 "right": (w / 2, 0, 0, 0, 90, d, h, colour.shadow(color, 0.55)), "top": (0, -h / 2, 0, 90, 0, w, d, colour.light(color, 0.42)), "bottom": (0, h / 2, 0, -90, 0, w, d, colour.shadow(color, 0.9))}
        if unknown := set(faces) - set(sides):
            raise ValueError(f"{id!r} has no face {', '.join(sorted(unknown))}: use {', '.join(sides)}")
        for name, (px, py, pz, ax, ay, fw, fh, c) in sides.items():
            side = Place(px, py, pz, ax, ay, 0, 1, place)
            kids.append((f"{id}_{name}", side, [Rect(f"{id}_{name}_c", w=fw + 2 * half, h=fh + 2 * half, r=r, fill=c), *faces.get(name, ())]))
        self._add(id, place, lambda: Group(id, children=[self._face(*k, True) for k in kids]))
        return place

    def letters(self, id: str, text: str, size: float = 260, depth: float = 60, color: str = "#ffffff", side: str | None = None, *, weight: int = 900, family: str = "Inter", steps: int | None = None,
                x: Any = 540, y: Any = 960, z: Any = 0.0, rx: Any = 0.0, ry: Any = 0.0, rz: Any = 0.0, scale: Any = 1.0) -> Place:
        """Solid letters: the camera sees their thickness when it goes around them. For up to 60 degrees to each side."""
        place = Place(x, y, z, rx, ry, rz, scale)
        side, n = side or colour.shadow(color, 0.7), steps or max(3, min(14, round(depth / 7)))
        kids = []
        for k in range(n, -1, -1):
            where = Place(0, 0, depth * k / n, 0, 0, 0, 1, place)
            tone = color if k == 0 else colour.mix(side, colour.shadow(side, 0.5), k / n)
            kids.append((f"{id}_{k}", where, [Text(f"{id}_{k}t", text=text, size=size, weight=weight, family=family, fill=tone)]))
        self._add(id, place, lambda: Group(id, children=[self._face(*k, False) for k in kids]))
        return place

    def floor(self, id: str, y: float = 1500, color: str = "#4fd8ff", *, w: float = 5200, long: float = 6400, step: float = 320, line: float = 6, field: str | None = None, roof: bool = False) -> Place:
        """A grid that goes to the horizon, the quickest way to feel that a camera moves. `roof=True` hangs it above."""
        bars = [(x - line / 2, 0.0, x + line / 2, long) for x in _range(w, step)] + [(-w / 2, q, w / 2, q + line * 1.6) for q in _range(long, step, 0.0)]
        place = Place(self.center[0], y, 0)
        flat = lambda boxes: Outline(lambda t: "".join(self._slab(place, *b, t) for b in boxes) or "M0 0")
        kids: list[Element] = [Path(f"{id}_g", d=flat([(-w / 2, 0.0, w / 2, long)]), fill=field)] if field else []
        place.last = True
        self._add(id, place, lambda: Group(id, children=[*kids, Path(f"{id}_l", d=flat(bars), fill=color)]))
        return place

    def _slab(self, place: Place, x0: float, z0: float, x1: float, z1: float, t: float) -> str:
        """A rectangle lying at the height of `place`, cut where it passes behind the camera. It begins behind the viewer's feet."""
        lens, f = self.state("lens", t), self.focal(t)
        near, back = lens * NEAR, -900
        v = [self._view(place.world((x, 0, z + back), t), t) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
        out = []
        for a, b in zip(v, [*v[1:], v[0]], strict=True):
            da, db = lens + a[2] - near, lens + b[2] - near
            if da >= 0:
                out.append(a)
            if (da >= 0) != (db >= 0):
                k = da / (da - db)
                out.append(tuple(p + (q - p) * k for p, q in zip(a, b, strict=True)))
        at_ = lambda p: f"{self.center[0] + f * p[0] / (lens + p[2]):.1f} {self.center[1] + f * p[1] / (lens + p[2]):.1f}"
        return "M" + "L".join(map(at_, out)) + "Z" if len(out) > 2 else ""

    def ring(self, id: str, items: Sequence[Sequence[Element]], radius: float = 900, *, x: Any = 540, y: Any = 960, z: Any = 0.0, turn: Any = 0.0, tip: Any = 0.0) -> list[Place]:
        """A carousel: each item (a list of elements around 0, 0) stands on a circle and looks out. Turn it with `turn`; the item k is in front when turn = 360 k / n."""
        hub, out = Place(0, 0, 0, 0, turn, 0, 1, Place(x, y, z, tip)), []
        for k, kids in enumerate(items):
            arm = Place(0, 0, 0, 0, -360 * k / len(items), 0, 1, hub)
            place = Place(0, 0, -radius, 0, 0, 0, 1, arm)
            self._add(f"{id}_{k}", place, lambda k=k, place=place, kids=kids: self._face(f"{id}_{k}", place, list(kids), False))
            out.append(place)
        return out

    # -- its movement ------------------------------------------------------------
    def to(self, when: float, dur: float = 1.0, *, look: Place | None = None, ease: Any = "smooth", **axes: float) -> Camera3D:
        """Go to x, y, z (px travelled: right, down, in), rx, ry, rz (degrees around what it looks at), zoom, lens. `look=` a layer, card or box: the travel that puts it in the centre, face to face.
        lens alone is the vertigo of the cinema: the subject keeps its size and the background comes or goes."""
        if look is not None:
            p = look.world((0, 0, 0), when + dur)
            axes = {"x": p[0] - self.home[0], "y": p[1] - self.home[1], "z": p[2], **axes}
            turned = [(a, getattr(look, a)) for a in ("rx", "ry") if isinstance(getattr(look, a), Anim) or getattr(look, a)]
            if len(turned) == 1 and look.parent is None:                       # in front of its face
                a, want = turned[0][0], -at(turned[0][1], when + dur)          # the nearest way to look straight at one of its sides
                axes.setdefault(a, want + look.sides * round((self._keys[a][-1].value - want) / look.sides))
        if unknown := set(axes) - set(AXES):
            raise ValueError(f"a camera has no {', '.join(sorted(unknown))}: use {', '.join(AXES)}")
        for a, v in axes.items():
            ks = self._keys[a]
            if when < ks[-1].t - 1e-6:
                raise ValueError(f"camera {self.id!r}: {a} starts to move at {when:.2f} s and its previous movement ends at {ks[-1].t:.2f} s")
            if when > ks[-1].t:
                ks.append(Key(when, ks[-1].value, "hold"))
            ks.append(Key(when + max(dur, 1e-3), float(v), ease))
        self._anims.clear()
        self._cache.clear()
        return self

    def whip(self, when: float, dur: float = 0.34, **axes: float) -> Camera3D:
        """A jerk to another place, with the weight of a head that turns: it starts at once and lands long."""
        return self.to(when, dur, ease=(0.7, 0.0, 0.1, 1.0), **axes)

    def shake(self, when: float, power: float = 1.0, dur: float = 0.55, seed: int = 1) -> Camera3D:
        """A blow: it jumps in every direction and in turn, and dies. power 0.5 a door, 1 a fall, 2.5 an explosion."""
        def wave(amp: float, freq: float, s: int) -> Any:
            return lambda t: amp * power * (1 - (t - when) / dur) ** 2 * _noise1((t - when) * freq, seed * 31 + s) if when <= t < when + dur else 0.0

        for a, amp, s in (("x", 62, 1), ("y", 74, 2), ("z", 60, 3), ("rz", 3.2, 4)):
            self._extra[a].append(wave(amp, 17, s))
        self._cache.clear()
        return self

    def handheld(self, amount: float = 1.0, seed: int = 7) -> Camera3D:
        """Somebody holds it: slow and small, and it never stops. 0.5 is hardly noticed; 2 is nervous."""
        for a, amp, freq, s in (("x", 11, 0.55, 1), ("y", 9, 0.7, 2), ("z", 14, 0.4, 3), ("rz", 0.55, 0.5, 4)):
            self._extra[a].append(lambda t, amp=amp, freq=freq, s=s: amp * amount * _noise1(t * freq, seed * 17 + s))
        self._cache.clear()
        return self

    def beat(self, beats: Sequence[float], amount: float = 0.05, dur: float = 0.32) -> Camera3D:
        """It pushes in on each beat and comes back."""
        times = sorted(beats)
        self._extra["zoom"].append(lambda t: sum(amount * (1 - (t - b) / dur) ** 3 for b in times if b <= t < b + dur))
        self._cache.clear()
        return self

    def sharp(self, when: float, z: float | Place, dur: float = 0.6, strength: float = 1.0) -> Camera3D:
        """Depth of field: what is at `z` (or a layer) is sharp and the rest is blurred by its distance. Call it again and the focus travels."""
        depth = z.world((0, 0, 0), when)[2] if isinstance(z, Place) else float(z)
        self._open = max(self._open, strength)
        if self._sharp is None:
            self._sharp = [Key(0.0, depth)]
        else:
            self._sharp += [Key(max(when, self._sharp[-1].t), self._sharp[-1].value, "hold"), Key(when + dur, depth, "smooth")]
        return self

    # -- the numbers -------------------------------------------------------------
    def state(self, axis: str, t: float) -> float:
        got = self._cache.get(t)
        if got is None:
            if not self._anims:
                self._anims = {a: Anim(list(ks)) for a, ks in self._keys.items()}
            if len(self._cache) > 4000:
                self._cache.clear()
            got = self._cache[t] = tuple(self._anims[a].value(t) + sum(f(t) for f in self._extra[a]) for a in AXES)
        return got[AXES.index(axis)]

    def focal(self, t: float) -> float:
        return self.state("lens", t) * self.state("zoom", t)

    def _view(self, p: P3, t: float) -> P3:
        x, y, z, rx, ry, rz = (self.state(a, t) for a in AXES[:6])
        return _turn(rx, ry, rz)(p[0] - self.home[0] - x, p[1] - self.home[1] - y, p[2] - z)

    def screen(self, p: P3, t: float) -> P3:
        """Where a point of the world is on the frame, and how many px measures there one of its px."""
        X, Y, Z = self._view(p, t)
        k = self.focal(t) / max(self.state("lens", t) * 0.05, self.state("lens", t) + Z)
        return self.center[0] + X * k, self.center[1] + Y * k, k

    def depth(self, place: Place, t: float) -> float:
        return self._view(place.world((0, 0, 0), t), t)[2] + (1e6 if place.last else 0.0)

    def _pose(self, place: Place, t: float) -> tuple[float, float, float, float]:
        """x, y, scale and turn on the frame of something small standing there."""
        x, y, k = self.screen(place.world((0, 0, 0), t), t)
        a = self._view(place.world((1, 0, 0), t), t)
        b = self._view(place.world((0, 0, 0), t), t)
        dx, dy = a[0] - b[0], a[1] - b[1]
        return x, y, max(1e-4, k * place.size(t)), math.degrees(math.atan2(dy, dx)) if abs(dy) > 1e-9 else 0.0

    def _order(self, places: Sequence[Place], t: float) -> list[int]:
        return sorted(range(len(places)), key=lambda i: (-self.depth(places[i], t), i))

    def _seen(self, place: Place, t: float) -> float:
        """What goes past the camera fades in the last stretch, instead of bursting on the glass."""
        if place.last:
            return 1.0
        lens = self.state("lens", t)
        return max(0.0, min(1.0, ((lens + self.depth(place, t)) / lens - 0.1) / 0.14))

    def _front(self, place: Place, t: float) -> float:
        a, b, c = (self.screen(place.world(p, t), t) for p in ((0, 0, 0), (1, 0, 0), (0, 1, 0)))
        return 1.0 if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0 else 0.0

    # -- the result ----------------------------------------------------------------
    def element(self, dur: float) -> Group:
        """Everything as the camera sees it during `dur` seconds, from far to near."""
        if not self.things:
            raise ValueError(f"camera {self.id!r} has nothing in front of it: add layers before element()")
        times = [i * dur / 60 for i in range(61)]
        ready = [(p, self._through(p, draw())) for p, draw in self.things]
        order = lambda t: self._order([p for p, _ in ready], t)
        first = order(0.0)
        if all(order(t) == first for t in times):
            return Group(self.id, children=[ready[i][1] for i in first])
        # only those that change places need the pile
        moving = [i for i in first if any(order(t).index(i) != first.index(i) for t in times)]
        lo, hi = min(first.index(i) for i in moving), max(first.index(i) for i in moving)
        pile = [ready[i] for i in first[lo:hi + 1]]
        return Group(self.id, children=[*(ready[i][1] for i in first[:lo]), _Pile(f"{self.id}_pile", pile, self), *(ready[i][1] for i in first[hi + 1:])])

    def _through(self, place: Place, e: Element) -> Element:
        """Focus, fog and shutter of one thing."""
        fx: list[Effect] = []
        if self.shutter:
            fx.append(motion_blur(_Of(lambda t: self.screen(place.world((0, 0, 0), t), t)[0]), _Of(lambda t: self.screen(place.world((0, 0, 0), t), t)[1]), self.shutter))
        if self._sharp is not None:
            sharp = Anim(list(self._sharp))

            def blur(t: float) -> float:
                far = self.depth(place, t)
                away = far - self._view((self.home[0], self.home[1], sharp.value(t)), t)[2]
                return min(26.0, 15 * self._open * abs(away) / max(300.0, self.state("lens", t) + far))

            fx.append(focus(_Of(blur)))
        if self.fog and not place.last:
            c, a, b = self.fog
            fx.append(grade(tint=c, mix=_Of(lambda t: max(0.0, min(0.94, (self.depth(place, t) - a) / (b - a))))))
        w, h = self.center[0] * 2, self.center[1] * 2
        return Shader(f"{e.id}_lens", [e], *fx, area=(-60.3, -60.3, w + 120.6, h + 120.6)) if fx else e


def _range(size: float, step: float, start: float | None = None) -> list[float]:
    """Places every `step` px: from the centre to both sides, or from `start`."""
    if start is not None:
        return [start + k * step for k in range(int(size // step) + 1)]
    n = int(size / 2 // step)
    return [k * step for k in range(-n, n + 1)]


__all__ = ["Camera3D", "Place"]
