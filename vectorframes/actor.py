"""Actors: a vector character that emotes and reacts on cue.

Give it any body (a sprite, a logo, a box) or use the built-in blob. Expressions and actions are placed at
times, usually word times, and layer on top of an idle breath and automatic blinks:

    hero = Actor("hero", color="#39ff88", x=540, y=1150)
    hero.express("sad", 0).express("shocked", T("trueno")).act("jump", T("salto"))
    scene.add(hero.element(duration))

`y` is the ground line: squash, stretch and lean pivot on it.
"""

from __future__ import annotations

import random
from typing import Any

from vectorframes.animation import Anim, Key, Layered, keys, loop
from vectorframes.elements import Element, Ellipse, Group, Path, Rect

# expression -> eye (width, height, pupil dy, or "arc_up"/"arc_down"), brow (inner dy, angle) or None, mouth
EXPRESSIONS: dict[str, dict[str, Any]] = {
    "neutral": {"eye": (1.0, 1.0), "look": (0, 0), "brow": None, "mouth": "flat"},
    "happy": {"eye": "arc", "look": (0, 0), "brow": None, "mouth": "grin"},
    "sad": {"eye": (1.0, 0.9), "look": (0, 0.35), "brow": (-0.02, -20), "mouth": "frown"},
    "crying": {"eye": (1.0, 0.75), "look": (0, 0.35), "brow": (-0.02, -24), "mouth": "frown", "tears": True},
    "angry": {"eye": (1.0, 0.8), "look": (0, 0), "brow": (0.05, 22), "mouth": "frown"},
    "shocked": {"eye": (1.25, 1.35), "look": (0, 0), "brow": (-0.12, 0), "mouth": "o", "pupil": 0.45},
    "doubtful": {"eye": (1.0, 0.7), "look": (0.4, 0), "brow": "uneven", "mouth": "skew"},
    "proud": {"eye": (1.0, 0.45), "look": (0, 0), "brow": (-0.03, 8), "mouth": "smirk"},
    "determined": {"eye": (1.0, 0.7), "look": (0, 0), "brow": (0.03, 14), "mouth": "flat"},
    "tired": {"eye": (1.0, 0.35), "look": (0, 0.2), "brow": (0.0, -8), "mouth": "flat"},
}

# action -> {property: [(dt, offset, ease), ...]}; x/y are fractions of the actor's size, scales are deltas.
# dt = 0 is the moment that must land on the word, so anticipation sits at negative times.
ACTIONS: dict[str, dict[str, list[tuple]]] = {
    "jump": {"y": [(-0.05, 0), (0.18, -0.55, "out"), (0.40, 0, "in")],
             "scale_y": [(-0.22, 0), (-0.06, -0.22, "out"), (0.08, 0.16, "out"), (0.36, 0.08), (0.44, -0.2, "out"), (0.70, 0, "punch")],
             "scale_x": [(-0.22, 0), (-0.06, 0.16, "out"), (0.08, -0.1, "out"), (0.36, -0.05), (0.44, 0.18, "out"), (0.70, 0, "punch")]},
    "startle": {"y": [(0, 0), (0.07, -0.16, "out"), (0.2, 0, "in")],
                "scale_y": [(0, 0), (0.07, 0.2, "out"), (0.45, 0, "smooth")], "scale_x": [(0, 0), (0.07, -0.12, "out"), (0.45, 0, "smooth")]},
    "shiver": {"x": [(0, 0)] + [(0.05 * i, 0.025 * (-1) ** i, "linear") for i in range(1, 14)] + [(0.72, 0)]},
    "nod": {"rotation": [(0, 0), (0.12, 7, "out"), (0.26, 0, "smooth"), (0.38, 5, "out"), (0.55, 0, "smooth")]},
    "refuse": {"rotation": [(0, 0), (0.1, -8, "out"), (0.25, 8, "smooth"), (0.4, -6, "smooth"), (0.55, 0, "smooth")]},
    "squash": {"scale_y": [(-0.03, 0), (0.05, -0.35, "out"), (0.5, 0, "elastic_out")], "scale_x": [(-0.03, 0), (0.05, 0.28, "out"), (0.5, 0, "elastic_out")]},
    "push": {"rotation": [(-0.2, 0), (-0.05, -6, "out"), (0.12, 12, "in"), (0.6, 0, "smooth")], "x": [(-0.2, 0), (-0.05, -0.05, "out"), (0.12, 0.1, "in"), (0.6, 0, "smooth")]},
    "lean-in": {"rotation": [(-0.05, 0), (0.35, 9, "smooth")]},
    "droop": {"scale_y": [(0, 0), (0.5, -0.13, "smooth")], "scale_x": [(0, 0), (0.5, 0.06, "smooth")]},
    "puff-up": {"scale_y": [(-0.1, 0), (0.0, -0.06), (0.3, 0.14, "punch")], "scale_x": [(-0.1, 0), (0.0, 0.05), (0.3, 0.1, "punch")]},
    "drop-in": {"y": [(-0.35, -4.5, "linear"), (0, 0, "in")], "scale_y": [(0, 0), (0.06, -0.3, "out"), (0.5, 0, "elastic_out")],
                "scale_x": [(0, 0), (0.06, 0.24, "out"), (0.5, 0, "elastic_out")]},
}


class Actor:
    def __init__(self, id: str, *, x: float = 540, y: float = 1150, size: float = 420, color: str = "#5b8cff",
                 shade: str | None = None, ink: str = "#11151c", body: Element | list[Element] | None = None,
                 face_y: float = -0.52, face_scale: float = 1.0, shadow: str | None = "#000000", seed: int = 1) -> None:
        self.id, self.x, self.y, self.size, self.color, self.ink = id, x, y, size, color, ink
        self.shade, self.body, self.face_y, self.face_scale, self.shadow, self.seed = shade, body, face_y, face_scale, shadow, seed
        self.expressions: list[tuple[float, str]] = []
        self.actions: list[tuple[float, str]] = []
        self.moves: dict[str, list[Key]] = {"x": [], "y": []}

    # -- direction --------------------------------------------------------------
    def express(self, name: str, t: float = 0.0) -> Actor:
        if name not in EXPRESSIONS:
            raise ValueError(f"unknown expression {name!r}; choose from {sorted(EXPRESSIONS)}")
        self.expressions.append((max(0.0, t), name))
        return self

    def act(self, name: str, t: float) -> Actor:
        if name not in ACTIONS:
            raise ValueError(f"unknown action {name!r}; choose from {sorted(ACTIONS)}")
        self.actions.append((t, name))
        return self

    def move(self, t: float, *, x: float | None = None, y: float | None = None, dur: float = 0.5, ease: Any = "smooth") -> Actor:
        """Travel to an absolute position, leaving at `t`."""
        for axis, v in (("x", x), ("y", y)):
            if v is not None:
                ks = self.moves[axis]
                last = ks[-1].value if ks else getattr(self, axis)
                ks += [Key(t, last, "hold"), Key(t + dur, v, ease)]
        return self

    # -- drawing ----------------------------------------------------------------
    def _default_body(self) -> list[Element]:
        s, i = self.size, self.id
        k = s / 2
        d = (f"M{-k:.1f} 0C{-k * 1.12:.1f} {-s * 0.5:.1f} {-k * 0.85:.1f} {-s:.1f} 0 {-s:.1f}"
             f"C{k * 0.85:.1f} {-s:.1f} {k * 1.12:.1f} {-s * 0.5:.1f} {k:.1f} 0Q0 {s * 0.09:.1f} {-k:.1f} 0Z")
        out: list[Element] = [Path(f"{i}_body", d=d, fill=self.color)]
        out.append(Ellipse(f"{i}_belly", x=0, y=-s * 0.03, rx=k * 0.72, ry=s * 0.07, fill=self.shade or "#000000", opacity=1 if self.shade else 0.14))
        out.append(Ellipse(f"{i}_shine", x=-k * 0.42, y=-s * 0.83, rx=s * 0.07, ry=s * 0.035, rotation=-32, fill="#ffffff", opacity=0.55))
        return out

    def _mouth(self, kind: str, id: str, u: float) -> Element:
        w = {"stroke": self.ink, "stroke_width": u * 0.055, "fill": None}
        y = u * 0.21
        if kind == "o":
            return Ellipse(id, y=y + u * 0.03, rx=u * 0.065, ry=u * 0.09, fill=self.ink)
        if kind == "grin":
            return Path(id, y=y - u * 0.03, d=f"M{-u * .15:.1f} 0H{u * .15:.1f}Q{u * .13:.1f} {u * .17:.1f} 0 {u * .17:.1f}Q{-u * .13:.1f} {u * .17:.1f} {-u * .15:.1f} 0Z", fill=self.ink)
        d = {"flat": f"M{-u * .09:.1f} 0H{u * .09:.1f}",
             "frown": f"M{-u * .12:.1f} {u * .05:.1f}Q0 {-u * .07:.1f} {u * .12:.1f} {u * .05:.1f}",
             "skew": f"M{-u * .1:.1f} {u * .03:.1f}Q0 {-u * .03:.1f} {u * .11:.1f} {-u * .03:.1f}",
             "smirk": f"M{-u * .1:.1f} 0Q{u * .05:.1f} {u * .08:.1f} {u * .14:.1f} {-u * .05:.1f}"}[kind]
        return Path(id, y=y, d=d, **w)

    def _face(self, name: str, n: int, opacity: Any, blink: Any) -> Group:
        e, u = EXPRESSIONS[name], self.size * self.face_scale
        p = f"{self.id}_f{n}"
        g = Group(p, opacity=opacity)
        gap, r = u * 0.17, u * 0.095
        eyes = Group(f"{p}_eyes", scale_y=blink)
        for s, side in ((-1, "l"), (1, "r")):
            if e["eye"] == "arc":
                eyes.add(Path(f"{p}_e{side}", x=s * gap, y=0, d=f"M{-r:.1f} {r * .4:.1f}Q0 {-r * 1.1:.1f} {r:.1f} {r * .4:.1f}",
                              fill=None, stroke=self.ink, stroke_width=u * 0.05))
                continue
            ew, eh = e["eye"]
            pr = r * e.get("pupil", 0.68)
            lx, ly = e["look"]
            py = max(-1, min(1, ly)) * max(0.0, r * eh - pr * min(1, eh))
            eyes.add(Ellipse(f"{p}_w{side}", x=s * gap, rx=r * ew, ry=r * eh, fill="#ffffff"),
                     Ellipse(f"{p}_p{side}", x=s * gap + lx * r * 0.4, y=py, rx=pr, ry=min(pr, r * eh), fill=self.ink))
        g.add(eyes)
        if e["brow"]:
            for s, side in ((-1, "l"), (1, "r")):
                dy, ang = ((-0.07, 0) if s < 0 else (0.02, 6)) if e["brow"] == "uneven" else e["brow"]
                g.add(Rect(f"{p}_b{side}", x=s * gap, y=u * (dy - 0.14), w=u * 0.17, h=u * 0.04, r=u * 0.02,
                           rotation=-s * ang if e["brow"] != "uneven" else ang, fill=self.ink))
        g.add(self._mouth(e["mouth"], f"{p}_m", u))
        if e.get("tears"):
            for s, side in ((-1, "l"), (1, "r")):
                fall = loop((0, u * 0.1), (0.7, u * 0.42, "in")) if s < 0 else loop((0.2, u * 0.1), (0.9, u * 0.42, "in"))
                g.add(Path(f"{p}_t{side}", x=s * gap * 1.15, y=fall, d=f"M0 {-u * .05:.1f}Q{u * .045:.1f} {u * .01:.1f} 0 {u * .03:.1f}Q{-u * .045:.1f} {u * .01:.1f} 0 {-u * .05:.1f}Z",
                           fill="#8fd8ff"))
        return g

    def element(self, duration: float) -> Group:
        """The finished character as one Group, in scene-local time."""
        i, s = self.id, self.size
        ex: list[tuple[float, str]] = []
        for t, name in sorted(self.expressions, key=lambda e: e[0]) or [(0.0, "neutral")]:
            ex = [e for e in ex if e[0] < t] + [(t, name)]
        if ex[0][0] > 0:
            ex.insert(0, (0.0, "neutral"))
        # blinks: automatic, plus one hiding every expression change
        rng = random.Random(self.seed * 7919)
        changes = [t for t, _ in ex[1:]]
        blinks, t = [], 1.2 + rng.random()
        while t < duration - 0.3:
            if all(abs(t - c) > 0.4 for c in changes):
                blinks.append(t)
            t += 1.8 + rng.random() * 2
        bk = [Key(0, 1)]
        for b in sorted(blinks + changes):
            if b - 0.06 > bk[-1].t:
                bk += [Key(b - 0.06, 1, "hold"), Key(b, 0.08, "in"), Key(b + 0.09, 1, "out")]
        blink = Anim(bk) if len(bk) > 1 else 1.0
        face = Group(f"{i}_face", y=self.face_y * s)
        for n, (t0, name) in enumerate(ex):
            on = [Key(0, 1 if t0 <= 0 else 0)]
            if t0 > 0:
                on.append(Key(t0, 1, "hold"))
            if n + 1 < len(ex):
                on.append(Key(ex[n + 1][0], 0, "hold"))
            face.add(self._face(name, n, Anim(on) if len(on) > 1 else 1.0, blink))
        layers: dict[str, list[Anim]] = {"x": [], "y": [], "rotation": [], "scale_x": [], "scale_y": []}
        for t0, name in self.actions:
            for prop, ks in ACTIONS[name].items():
                k = s if prop in ("x", "y") else 1.0
                layers[prop].append(keys(*[(t0 + q[0], q[1] * k, *q[2:]) for q in ks]))
        layers["scale_y"].append(loop((0, 0), (0.9, 0.018, "smooth"), (1.8, 0, "smooth")))  # breath
        body = [self.body] if isinstance(self.body, Element) else (self.body or self._default_body())
        rig = Group(f"{i}_rig", x=Layered(0, *layers["x"]), y=Layered(0, *layers["y"]), rotation=Layered(0, *layers["rotation"]),
                    scale_x=Layered(1, *layers["scale_x"]), scale_y=Layered(1, *layers["scale_y"]), children=[*body, face])
        out = Group(i, x=Anim(self.moves["x"]) if self.moves["x"] else self.x, y=Anim(self.moves["y"]) if self.moves["y"] else self.y)
        if self.shadow:
            out.add(Ellipse(f"{i}_shadow", y=s * 0.03, rx=s * 0.5, ry=s * 0.06, fill=self.shadow, opacity=0.18))
        return out.add(rig)
