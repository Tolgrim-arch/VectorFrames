"""Executable storyboards: the markdown the user approves is what drives the video.

`Storyboard.load("storyboard.md", words)` reads each scene block, resolves every quoted cue to the time its
word is spoken, and `build()` returns a Composition with cuts, camera, transitions, acting, on-screen text and
matching sound already in place. The code only has to draw what is inside each scene:

    board = Storyboard.load(HERE / "storyboard.md", words)

    @board.scene("hook")
    def hook(s):                      # s: Shot (local time, cues, the beat's fields)
        return [ground(), s.perform(Actor("cloud")).element(s.duration)]

    composition = board.build()

Scenes without a drawing function become placeholders, so an animatic exists before any artwork (and, with
estimated word times, before the voice is recorded).

Scene block (fields marked * drive the engine; anything else is a note):

    ### Scene 2 — storm · "Empuja más"
    - Joint: BUT                          *so | but
    - Energy: 4                           *1-5
    - Change: hopeful → scared             checked
    - Question: will it ever rain?         checked
    - Shot: close                         *wide | medium | close | extreme
    - Focus: 540, 900                     *point the camera zooms on
    - Camera: push-in; shake on "trueno"  *push-in pull-out drift-left drift-right rise sink hold, shake/punch on "word"
    - Acting: angry; push on "empuja"     *expression or action; several actors: "flower: sad on ..."
    - Text: "0 GOTAS" on "nada"           *
    - Transition out: whip-left           *cut match flash whip-* slide-* zoom-in zoom-out
    - Sound: explosion on "trueno" (peak) *any SFX preset
    - Background: #101418                 *
    - Hold: 2.0                           *last scene only: seconds after the last word
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from vectorframes.actor import ACTIONS, EXPRESSIONS, Actor
from vectorframes.align import Word
from vectorframes.animation import Anim, Key, Layered, keys, pop_in
from vectorframes.captions import caption_elements, find_phrase, measure
from vectorframes.composition import Composition, Scene
from vectorframes.elements import Element, Group, Rect, Text
from vectorframes.shapes import flash

SHOTS = {"wide": 1.0, "medium": 1.15, "close": 1.5, "extreme": 2.2}
MOVES = ("push-in", "pull-out", "drift-left", "drift-right", "rise", "sink", "hold")
HITS = ("shake", "punch")
_DIRS = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}
TRANSITIONS = ("cut", "match", "flash", "zoom-in", "zoom-out", *(f"{k}-{d}" for k in ("whip", "slide") for d in _DIRS))
_TRANSITION_SFX = {"whip": "whoosh", "slide": "swish", "zoom-in": "sweep-up", "zoom-out": "sweep-down"}
CUT_LEAD = 0.08  # cut slightly before the word so the picture arrives with its consonant


class StoryboardError(ValueError):
    """Every problem found, not just the first."""


@dataclass
class Cue:
    what: str
    word: str | None = None
    note: str = ""       # "(peak)" -> "peak"
    target: str = ""     # "flower: sad" -> "flower"
    t: float = 0.0       # global seconds, once resolved


@dataclass
class Beat:
    n: int
    id: str
    cue: str | None
    fields: dict[str, str] = field(default_factory=dict)
    start: float = 0.0
    end: float = 0.0
    camera: list[Cue] = field(default_factory=list)
    acting: list[Cue] = field(default_factory=list)
    text: list[Cue] = field(default_factory=list)
    sound: list[Cue] = field(default_factory=list)

    def get(self, name: str, default: str = "") -> str:
        return self.fields.get(name, default)

    @property
    def energy(self) -> int | None:
        m = re.match(r"[1-5]\b", self.get("energy"))
        return int(m.group()) if m else None

    @property
    def shot(self) -> str:
        return self.get("shot", "medium").lower()

    @property
    def transition(self) -> str:
        return self.get("transition out", "cut").split(" ")[0].lower().rstrip(",;.")

    @property
    def joint(self) -> str:
        return self.get("joint").split(" ")[0].lower().rstrip(",;.")

    @property
    def focus(self) -> tuple[float, float]:
        m = re.match(r"\s*([\d.]+)\s*,\s*([\d.]+)", self.get("focus"))
        return (float(m.group(1)), float(m.group(2))) if m else (540.0, 900.0)


_HEAD = re.compile(r"^###\s*Scene\s+(\d+)\s*[—–-]\s*([^·\n]+?)\s*(?:·\s*(.*))?$", re.IGNORECASE)
_FIELD = re.compile(r"^\s*[-*]\s*\**([A-Za-z][\w /'-]*?)\**\s*:\s*(.*)$")
_QUOTE = re.compile(r"[\"“«]([^\"”»]*)[\"”»]")
_CUE = re.compile(r"^(?:(?P<target>[\w-]+)\s*:\s*)?(?P<what>.+?)(?:\s+on\s+[\"“«](?P<word>[^\"”»]+)[\"”»])?\s*(?:\((?P<note>[^)]*)\))?$")


def _split(value: str) -> list[str]:
    """Split on ';' outside quotes."""
    out, cur, quoted = [], "", False
    for c in value:
        if c in '"“”«»':
            quoted = not quoted
        if c == ";" and not quoted:
            out.append(cur)
            cur = ""
        else:
            cur += c
    return [p.strip() for p in [*out, cur] if p.strip()]


def _cues(value: str) -> list[Cue]:
    out = []
    for part in _split(re.sub(r"<!--.*?-->", "", value)):
        m = _CUE.match(part)
        if m:
            out.append(Cue(m["what"].strip(), m["word"], (m["note"] or "").strip().lower(), m["target"] or ""))
    return out


def parse(markdown: str) -> list[Beat]:
    beats: list[Beat] = []
    for line in re.sub(r"<!--.*?-->", "", markdown, flags=re.DOTALL).splitlines():
        h = _HEAD.match(line)
        if h:
            q = _QUOTE.search(h.group(3) or "")
            slug = re.sub(r"[^a-z0-9]+", "-", h.group(2).lower()).strip("-") or f"scene-{h.group(1)}"
            beats.append(Beat(int(h.group(1)), slug, q.group(1) if q else None))
        elif line.startswith("#"):
            if beats and not line.startswith("####"):
                beats.append(Beat(-1, "", None))  # a new section closes the last scene
        elif beats and (f := _FIELD.match(line)):
            beats[-1].fields[f.group(1).strip().lower()] = f.group(2).strip()
    beats = [b for b in beats if b.n >= 0]
    for b in beats:
        b.camera, b.acting = _cues(b.get("camera")), _cues(b.get("acting"))
        b.text, b.sound = _cues(b.get("text")), _cues(b.get("sound"))
    return beats


class Shot:
    """What a scene function receives: local time, resolved cues and the beat being drawn."""

    def __init__(self, board: Storyboard, beat: Beat) -> None:
        self.board, self.beat = board, beat
        self.start, self.end, self.duration = beat.start, beat.end, beat.end - beat.start

    def T(self, phrase: str) -> float:
        """Local time at which `phrase` starts being said."""
        return find_phrase(self.board.words, phrase, after=self.start - 0.01)[0] - self.start

    def perform(self, actor: Actor) -> Actor:
        """Apply this scene's Acting cues to the actor, starting from the mood it had when last seen."""
        mood = self.board._mood_before(self.beat, actor.id)
        if mood:
            actor.express(mood, 0)
        for c in self.board._acting_for(self.beat, actor.id):
            t = max(0.0, c.t - self.start)
            (actor.express if c.what in EXPRESSIONS else actor.act)(c.what, t)
        return actor


class Storyboard:
    def __init__(self, beats: list[Beat], words: list[Word], *, tail: float = 0.8, lead_actor: str | None = None) -> None:
        self.beats, self.words = beats, words
        self.lead = lead_actor
        self.draw: dict[str, Callable[[Shot], Any]] = {}
        hold = re.match(r"[\d.]+", beats[-1].get("hold")) if beats else None
        self.duration = round((words[-1].end if words else 0.0) + (float(hold.group()) if hold else tail), 3)
        self._resolve()

    @classmethod
    def load(cls, path: str | Path, words: list[Word], **kw: Any) -> Storyboard:
        return cls(parse(Path(path).read_text(encoding="utf-8")), words, **kw)

    # -- timing and validation --------------------------------------------------
    def _resolve(self) -> None:
        errs: list[str] = []
        if not self.beats:
            raise StoryboardError('no scenes found: each one starts with `### Scene N — name · "first words"`')
        ids = [b.id for b in self.beats]
        errs += [f"scene name {i!r} is used twice" for i in sorted({i for i in ids if ids.count(i) > 1})]
        t = 0.0
        for k, b in enumerate(self.beats):
            if k:
                if not b.cue:
                    errs.append(f'scene {b.n} ({b.id}): needs the words it starts on, e.g. · "Pero abajo"')
                    b.start = t
                else:
                    try:
                        w = find_phrase(self.words, b.cue, after=t + 0.2)[0]
                        b.start = round(max(t, w - CUT_LEAD), 4)
                    except KeyError:
                        errs.append(f"scene {b.n} ({b.id}): {b.cue!r} is not said after {t:.2f} s")
                        b.start = t
                self.beats[k - 1].end = b.start
            t = b.start
        self.beats[-1].end = self.duration
        for b in self.beats:
            where = f"scene {b.n} ({b.id})"
            if b.shot not in SHOTS:
                errs.append(f"{where}: unknown shot {b.shot!r}; use {', '.join(SHOTS)}")
            if b.transition not in TRANSITIONS:
                errs.append(f"{where}: unknown transition {b.transition!r}; use {', '.join(TRANSITIONS)}")
            errs += [f"{where}: unknown camera move {c.what!r}; use {', '.join(MOVES + HITS)}" for c in b.camera if c.what not in MOVES + HITS]
            errs += [f"{where}: unknown acting {c.what!r}; expressions: {', '.join(EXPRESSIONS)}; actions: {', '.join(ACTIONS)}"
                     for c in b.acting if c.what not in EXPRESSIONS and c.what not in ACTIONS]
            if b.sound:
                from vectorframes import sfx

                known = {p["id"] for p in sfx.presets()}
                errs += [f"{where}: unknown sound {c.what!r} (see `vectorframes sfx list`)" for c in b.sound if c.what not in known]
            for c in b.camera + b.acting + b.text + b.sound:
                c.t = b.start
                if c.word:
                    try:
                        c.t = find_phrase(self.words, c.word, after=b.start - 0.01)[0]
                    except KeyError:
                        c.t = float("inf")
                    if c.t >= b.end:
                        errs.append(f"{where}: {c.word!r} is not said during this scene ({b.start:.2f}–{b.end:.2f} s)")
        if errs:
            raise StoryboardError("storyboard problems:\n- " + "\n- ".join(errs))

    # -- acting -----------------------------------------------------------------
    def _acting_for(self, beat: Beat, actor_id: str) -> list[Cue]:
        """Cues naming this actor, plus the unnamed ones when it is the lead (the first actor to perform)."""
        if self.lead is None:
            self.lead = actor_id
        return [c for c in beat.acting if c.target == actor_id or (not c.target and actor_id == self.lead)]

    def _mood_before(self, beat: Beat, actor_id: str) -> str | None:
        mood = None
        for b in self.beats[: self.beats.index(beat)]:
            for c in self._acting_for(b, actor_id):
                if c.what in EXPRESSIONS:
                    mood = c.what
        return mood

    # -- building ---------------------------------------------------------------
    def scene(self, name: str) -> Callable:
        """Decorator registering the function that draws scene `name`."""
        if name not in {b.id for b in self.beats}:
            raise StoryboardError(f"no scene named {name!r} in the storyboard; it has {[b.id for b in self.beats]}")

        def reg(fn: Callable[[Shot], Any]) -> Callable[[Shot], Any]:
            self.draw[name] = fn
            return fn

        return reg

    def _camera(self, b: Beat, children: list[Element], w: int, h: int) -> Element:
        d, z = b.end - b.start, SHOTS[b.shot]
        sx, xs, ys = [], [], []
        for c in b.camera:
            t = c.t - b.start
            if c.what == "push-in":
                sx.append(keys((t, 0), (d, 0.16 * z, "smooth" if c.word else "linear")))
            elif c.what == "pull-out":
                sx.append(keys((t, 0.22 * z), (d, 0, "out")))
            elif c.what in ("drift-left", "drift-right"):
                v = 45 if c.what == "drift-left" else -45
                xs.append(keys((0, -v), (d, v, "linear")))
            elif c.what in ("rise", "sink"):
                v = 60 if c.what == "rise" else -60
                ys.append(keys((0, -v), (d, v, "smooth")))
            elif c.what == "punch":
                sx.append(keys((t, 0), (t + 0.08, 0.14 * z, "out"), (t + 0.5, 0.05 * z, "smooth")))
            elif c.what == "shake":
                for axis, s in ((xs, 1), (ys, -1)):
                    axis.append(keys((t, 0), *[(t + 0.04 * i, s * 34 * (0.78**i) * (-1) ** (i + (s < 0) * (i // 2)), "linear") for i in range(1, 12)], (t + 0.5, 0)))
        fx, fy = b.focus
        scale = Layered(z, *sx) if sx else z
        rig = Group("vf_cam", x=Layered(fx, *xs) if xs else fx, y=Layered(fy, *ys) if ys else fy, scale_x=scale, scale_y=scale,
                    children=[Group("vf_cam_in", x=-fx, y=-fy, children=children)])
        # transition rig: the end of this scene and the start of it (leaving the previous one)
        k = self.beats.index(b)
        t_in, t_out = (self.beats[k - 1].transition if k else "cut"), (b.transition if k + 1 < len(self.beats) else "cut")
        tx, ty, ts = [], [], []
        for name, leaving in ((t_in, False), (t_out, True)):
            kind, _, way = name.partition("-")
            if kind in ("whip", "slide"):
                dx, dy = _DIRS[way]
                span = min(d * 0.4, 0.16 if kind == "whip" else 0.28)
                for axis, v, full in ((tx, dx, w), (ty, dy, h)):
                    if v and leaving:
                        axis.append(keys((d - span, 0), (d, v * full * 0.6, "in")))
                    elif v:
                        axis.append(keys((0, -v * full * 0.6), (span * 1.6, 0, "snappy")))
            elif kind == "zoom":
                s = 1 if way == "in" else -1
                ts.append(keys((d - min(0.2, d * 0.4), 0), (d, 1.4 if s > 0 else -0.45, "in")) if leaving
                          else keys((0, -0.45 if s > 0 else 0.9), (0.32, 0, "snappy")))
        if not (tx or ty or ts):
            return rig
        s = Layered(1, *ts) if ts else 1.0
        return Group("vf_trans", x=Layered(w / 2, *tx), y=Layered(h / 2, *ty), scale_x=s, scale_y=s,
                     children=[Group("vf_trans_in", x=-w / 2, y=-h / 2, children=[rig])])

    def _texts(self, b: Beat, style: dict[str, Any]) -> list[Element]:
        out: list[Element] = []
        for i, c in enumerate(b.text):
            label = m.group(1) if (m := _QUOTE.search(c.what)) else c.what
            t0 = max(0.0, c.t - b.start - 0.04)
            t1 = b.text[i + 1].t - b.start - 0.04 if i + 1 < len(b.text) else None
            size = style.get("size", 78)
            wd = measure(label, size, 900)
            if wd > 800:
                size, wd = size * 800 / wd, 800
            on = [Key(0, 1 if t0 <= 0 else 0)] + ([Key(t0, 1, "hold")] if t0 > 0 else []) + ([Key(t1, 0, "hold")] if t1 else [])
            g = Group(f"vf_text{i}", x=540, y={"bottom": 1290, "center": 860}.get(c.note, style.get("y", 340)), opacity=Anim(on) if len(on) > 1 else 1.0,
                      rotation=style.get("tilt", -2), children=[
                          Rect(f"vf_text{i}_p", w=wd + size, h=size * 1.6, r=size * 0.22, fill=style.get("plate", "#ffffff")),
                          Text(f"vf_text{i}_t", text=label, size=size, weight=900, fill=style.get("color", "#11151c"))])
            g.scale(pop_in(t0, dur=0.32, start=0.5 if t0 <= 0 else 0.0))
            out.append(g)
        return out

    def _placeholder(self, s: Shot) -> list[Element]:
        """Animatic frame: a stand-in actor doing the scene's acting plus the notes that describe the shot."""
        b = s.beat
        names = list(dict.fromkeys(c.target or "" for c in b.acting)) or [""]
        out: list[Element] = [Rect("vf_floor", x=540, y=1150, w=3240, h=1900, anchor="center", fill="#ffffff", opacity=0.05)]
        out[0].y = 1150 + 950
        for i, n in enumerate(names):
            x = 540 if len(names) == 1 else 300 + 480 * i / (len(names) - 1)
            actor = Actor(n or self.lead or "lead", x=x, size=400 if len(names) == 1 else 300, color=("#7f8ea3", "#a08fb0", "#8fa395")[i % 3], seed=i + 1)
            out.append(s.perform(actor).element(s.duration))
        note = f"{b.n}. {b.id}" + (f" · {b.get('change')}" if b.get("change") else "")
        size = min(34.0, 34 * 860 / max(1.0, measure(note, 34, 700)))
        self._note = [Rect("vf_note_p", x=540, y=200, w=1080, h=84, fill="#000000", opacity=0.6),
                      Text("vf_note", text=note, x=540, y=200, size=size, weight=700, fill="#ffffff")]
        return out

    def build(self, *, width: int = 1080, height: int = 1920, fps: int = 30, background: str = "#151b24", captions: str | None = "bold_pop",
              caption_options: dict[str, Any] | None = None, text_style: dict[str, Any] | None = None) -> Composition:
        comp = Composition(width=width, height=height, fps=fps, placeholders=[b.id for b in self.beats if b.id not in self.draw])
        for k, b in enumerate(self.beats):
            shot = Shot(self, b)
            self._note: list[Element] = []
            drawn = (self.draw.get(b.id) or self._placeholder)(shot)
            els = [drawn] if isinstance(drawn, Element) else list(drawn)
            sc = Scene(b.id, round(b.end - b.start, 4), background=b.get("background", background).split(" ")[0])
            sc.add(self._camera(b, els, width, height), *self._texts(b, text_style or {}), *self._note)
            if k and self.beats[k - 1].transition == "flash":
                sc.add(flash("vf_flash", width, height, 0.0))
            comp.add(sc)
        if captions and self.words:
            comp.overlay(*caption_elements(self.words, captions, until=comp.duration, **{"y": 1530, "size": 88, "hero_size": 120, **(caption_options or {})}))
        return comp

    def sound_design(self, *, narration: str | Path | None = None, ambience: Any = None, **kw: Any):
        """SoundDesign with every transition and `Sound:` cue already placed. Add more cues to taste."""
        from vectorframes.sound import Ambience, SoundDesign

        sd = SoundDesign(self.duration, narration=narration, words=self.words, ambience=ambience or Ambience(level=0.05), **kw)
        for k, b in enumerate(self.beats):
            if k + 1 < len(self.beats):
                kind, _, way = b.transition.partition("-")
                name = _TRANSITION_SFX.get(b.transition) or _TRANSITION_SFX.get(kind)
                if name:
                    sd.transition(b.end, kind=name, direction=_DIRS.get(way, (0, 0))[0])
            for c in b.sound:
                sd.add(c.t, c.what, align=c.note if c.note in ("start", "peak", "end") else "start", duck=c.note != "loud")
        return sd
