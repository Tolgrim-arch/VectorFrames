"""Seeing inside things: layers that open one per beat, and X-rays. Needs numpy.

    body = Layers(v, [Layer("CARCASA", case, cut="z>0"), Layer("BOBINAS", coils, "lift", by=(0, 0, 9)), Layer("ROTOR", lambda t: motor.rotor(spin.turns(t)), "stay")],
                  beats=[8, 10, 12], close=28, camera=camera)
    c.solids(body.mesh(t), camera(t)); body.light(c, t)

Three ways to look inside, from the simplest: `mesh.cut("z>0")` is one cut that stays or moves; `Layers` opens an object from outside to inside, each layer on its beat, with its
sound and its name; `see`, `lens` and `sweep` are X-rays: the shell is a dark glass with a bright edge, and what is inside is solid, in its colours, and can be cut in half too.
"""

from __future__ import annotations

import itertools
import math
from collections.abc import Callable
from dataclasses import dataclass, replace

import numpy as np

from vectorframes.pulse.canvas import Canvas, rgb
from vectorframes.pulse.clock import smooth
from vectorframes.pulse.solid import Camera, Mesh, _plane, join

WAYS = ("cut", "lift", "clear", "stay")


@dataclass(frozen=True)
class Layer:
    """One layer of an object, and how it lets see what is behind.

    mesh: a mesh, or a function of the seconds if it moves (also while it is open).
    how: "cut" (a cut enters until `cut`), "lift" (it leaves by `by`, first along z and then aside, and stays there, as in an exploded view), "clear" (it turns into the shell of an X-ray), "stay" (it is only presented: the heart of the thing).
    cut: what is taken away, a text or several: "z>0", or ("x>0", "z>0") for a corner. The first one is the one that travels.
    at: the point of the thing that its name shows; to: where the name is written (pixels). Without `at` it has no label.
    """

    name: str
    mesh: Mesh | Callable[[float], Mesh]
    how: str = "cut"
    cut: str | tuple = "z>0"
    by: tuple[float, float, float] = (0.0, 0.0, 8.0)
    sound: str = ""
    at: tuple[float, float, float] | None = None
    to: tuple[float, float] | None = None
    side: str = ""

    def __post_init__(self) -> None:
        if self.how not in WAYS:
            raise ValueError(f"layer {self.name!r}: no way {self.how!r} to open it. Use {', '.join(WAYS)}")
        if (self.at is None) != (self.to is None):
            raise ValueError(f"layer {self.name!r}: a label needs both, at=(x, y, z) of the thing and to=(x, y) of the canvas")

    @property
    def conditions(self) -> tuple:
        one = isinstance(self.cut, str) or (len(self.cut) == 2 and not isinstance(self.cut[0], str) and not isinstance(self.cut[1], str | tuple | list))
        return (self.cut,) if one else tuple(self.cut)


SOUND = {"cut": "snip", "lift": "clack", "clear": "bell", "stay": "coin"}


class Layers:
    """An object that opens layer by layer, from the outside to the inside, each one ARRIVING on its beat.

    layers: from outside to inside. beats: one per layer. close: beat in which it is whole again, so that the video can loop. over: beats that each opening takes.
    camera: the camera of the scene, or a function of the seconds; only needed for the names. Each name goes away when the next one arrives (hold=True: they all stay);
    until: beat in which the scene ends and the last names with it (without it, `close` or the end of the video).
    The events are called `name` ("layers"): `v.glow("layers", t)` and `v.count("layers", t)` work as with any other.
    """

    def __init__(self, v, layers: list[Layer], beats: list[float], *, close: float | None = None, over: float = 0.75, camera: Camera | Callable[[float], Camera] | None = None, name: str = "layers", hold: bool = False, until: float | None = None,
                 gain: float = 0.9) -> None:
        if len(layers) != len(beats) or not layers:
            raise ValueError(f"{len(layers)} layers need as many beats, and there are {len(beats)}")
        if any(b <= a for a, b in itertools.pairwise(beats)) or (close is not None and close - over < beats[-1]):
            raise ValueError("the beats of the layers go up, and `close` comes at least `over` beats after the last one")
        stop = until if until is not None else close - over if close is not None else v.clock.beats
        if stop <= beats[-1]:
            raise ValueError(f"the scene of the layers ends at beat {stop:g}, before the last one opens ({beats[-1]:g})")
        self.v, self.layers, self.beats, self.close, self.over, self.name = v, list(layers), list(beats), close, over, name
        for i, (layer, b) in enumerate(zip(layers, beats, strict=True)):
            v.on(name, b, layer.sound or SOUND[layer.how], step=(0, 2, 4, 7, 9, 11, 14)[min(i, 6)], gain=gain)
            if layer.at is not None:
                if camera is None:
                    raise ValueError(f"layer {layer.name!r} has a label: give Layers the camera of the scene, camera=...")
                end = stop if hold or i == len(layers) - 1 else beats[i + 1]
                at = (lambda t, p=layer.at, i=i: (camera(t) if callable(camera) else camera).point(*(a + d for a, d in zip(p, self._shift(i, t), strict=True))))
                v.tag(b, end, layer.name, at, layer.to, side=layer.side, sound="")
        if close is not None:
            v.on(name + " close", close, "clack", gain=gain)
        self._far: dict[int, float] = {}

    def open(self, i: int, t: float) -> float:
        """How open layer i is, 0 to 1."""
        b = self.v.clock.to_beat(t)
        u = smooth((b - self.beats[i] + self.over) / self.over)
        return u if self.close is None else u * (1 - smooth((b - self.close + self.over) / self.over))

    def _shift(self, i: int, t: float) -> tuple[float, float, float]:
        """A cover comes out straight, along its axis (z), and then goes aside: it never crosses the shaft that goes through it."""
        k = self.open(i, t) if self.layers[i].how == "lift" else 0.0
        x, y, z = self.layers[i].by
        aside = smooth(2 * k - 1)
        return x * aside, y * aside, z * smooth(2 * k)

    def one(self, i: int, t: float) -> Mesh:
        """Layer i as it is at second t."""
        layer, u = self.layers[i], self.open(i, t)
        m = layer.mesh(t) if callable(layer.mesh) else layer.mesh
        if u < 1e-6 or layer.how == "stay":
            return m
        if layer.how == "lift":
            return m.move(*self._shift(i, t))
        if layer.how == "clear":
            return veil(m, u) if u > 0.02 else m
        first, *rest = layer.conditions
        n, d = _plane(first)
        if i not in self._far or callable(layer.mesh):
            self._far[i] = float((m.v @ np.array(n)).max())                         # it enters from the outside of the piece
        return m.cut((n, d + (max(self._far[i], d) - d) * (1 - u)), *rest)

    def mesh(self, t: float) -> Mesh:
        """Everything, as it is at second t."""
        return join([self.one(i, t) for i in range(len(self.layers))])

    def light(self, c: Canvas, t: float, colour: str = "#fff6d0") -> None:
        """The edge of the cut shines when it arrives. Call it just after `c.solids(body.mesh(t), cam)`."""
        c.lit_section(colour, self.v.glow(self.name, t, 0.16) if self.v.since(self.name, t, wrap=False) < 1 else 0.0)


# ----------------------------------------------------------------------------- X-rays
def veil(mesh: Mesh, amount: float = 1.0) -> Mesh:
    """The same thing as the shell of an X-ray: almost invisible, with a bright edge. Between 0 and 1 it dissolves. For `solids`, together with what it has inside."""
    a = min(max(amount, 0.0), 1.0)
    return replace(mesh, paint=tuple(replace(p, veil=a) for p in mesh.paint))


def see(c: Canvas, shell: Mesh, inside: Mesh, cam: Camera, *, amount: float = 1.0, cut: str | tuple = "", whole: Mesh | None = None, window: np.ndarray | None = None) -> None:
    """The thing in X-rays: its shell is a dark glass with a bright edge, and what is inside is solid, with its colours. It draws all of it: call it instead of `solids`.

    amount: 0 the closed thing .. 1 X-rays (`track` it, so that it ARRIVES on a beat). cut: also cuts the inside parts, "z>0" or f"z>{depth}" to let the cut enter; the shell stays whole.
    whole: parts that the cut respects (a shaft, a bolt, as in technical drawings). window: a mask outside of which the thing is closed (`lens` and `sweep` use it)."""
    parts = inside
    if cut:
        parts = inside.cut(*((cut,) if isinstance(cut, str) else cut))
    more = [] if whole is None else [whole]
    if window is not None:
        before = c.px.copy()
        c.solids(join([shell, inside, *more]), cam)
        closed, c.px = c.px, before
        if window.any():
            c.solids(join([veil(shell, amount), parts, *more]), cam)
            c.section &= window
        else:
            c.section = np.zeros((c.h, c.w), bool)
        c.px[~window] = closed[~window]
        return
    c.solids(join([veil(shell, amount), parts, *more]), cam)


def lens(c: Canvas, shell: Mesh, inside: Mesh, cam: Camera, x: float, y: float, r: float, *, cut: str | tuple = "", whole: Mesh | None = None, frame: str = "#ffd166", line: str = "#150d2c") -> None:
    """The closed thing, and a round window of X-rays that goes over it. It draws all of it, like `see`. Move x and y with `track`, so that it ARRIVES at each part on a beat."""
    see(c, shell, inside, cam, cut=cut, whole=whole, window=c.disc_mask(x, y, max(r, 0)))
    if r < 2:
        return
    c.circle(x, y, r + 1, line, width=5).circle(x, y, r + 1, frame, width=3)
    for k in range(4):                                                         # four marks, as in a viewfinder
        a = k * math.pi / 2
        c.stroke([(x + (r - 7) * math.cos(a), y + (r - 7) * math.sin(a)), (x + (r - 2) * math.cos(a), y + (r - 2) * math.sin(a))], frame)


def sweep(c: Canvas, shell: Mesh, inside: Mesh, cam: Camera, u: float, *, top: float = 120, bottom: float = 500, band: float = 0, cut: str | tuple = "", whole: Mesh | None = None, colour: str = "#8ff0ff") -> None:
    """A scanner that goes down the thing: u from 0 (at `top`) to 1 (at `bottom`), in pixels of the canvas. What it has passed stays in X-rays;
    with `band` only that many pixels behind the line do. It draws all of it, like `see`. `u=track(b, [(8, 0), (9, 0.25), (10, 0.5)], over=0.4)` makes it advance by hits."""
    y = top + (bottom - top) * min(max(u, 0), 1)
    w = np.zeros((c.h, c.w), bool)
    if u > 0:
        w[max(0, round((max(top, y - band) if band else top) / c.k)):max(0, round(y / c.k))] = True
    see(c, shell, inside, cam, cut=cut, whole=whole, window=None if w.all() else w)
    if 0 < u < 1:
        glow = np.clip(1 - np.abs((np.arange(c.h) + 0.5) * c.k - y) / 16, 0, 1)[:, None] ** 2
        lit = np.floor(glow * 5 + c.bayer * 0.9) / 5
        c.px = c.px + (np.array(rgb(colour), np.float32) - c.px) * np.clip(lit * 0.7, 0, 1)[..., None]
        c.rect(0, y - 1, c.w * c.k, 2, "#ffffff")


__all__ = ["Layer", "Layers", "lens", "see", "sweep", "veil"]
