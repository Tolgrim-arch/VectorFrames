"""Executable storyboards: storyboard.md describes every picture and also drives the video.

`Storyboard.load("storyboard.md", words)` reads each scene block, resolves every quoted cue to the time its
word is spoken, and `build()` returns a Composition with cuts, camera, transitions, acting and on-screen text
already in place. The code only has to draw what `Picture` and `Happens` describe:

    board = Storyboard.load(HERE / "storyboard.md", words)

    @board.scene("sky")
    def sky(s):                       # s: Shot (local time, cues, the scene's fields)
        return [ground(), air(s.T("atmosphere"))]

    composition = board.build()

Four fields say what the viewer sees and are required; the tool rejects a scene that nobody could draw from them.
The rest are optional and drive the engine. Leave out the ones the scene does not need.

    ### Scene 2 - air · "Pero cuando"                 (starts on these words)
    - Picture: what is in the frame, where, how big, lit how; what the eye reaches first
    - Happens: what changes on screen, in order, and what causes it
    - Says: what the picture tells that the voice does not
    - Carries: what stays or transforms from the previous scene (not in scene 1)
    - Offset: -0.4                        start the picture before (-) or after (+) those words, in seconds
    - Shot: close                         wide (default: the frame as drawn) | medium | close | extreme
    - Focus: 540, 900                     point the camera zooms on
    - Camera: push-in; shake on "trueno"  push-in pull-out drift-left drift-right rise sink hold, shake/punch on "word"
    - Acting: angry; push on "empuja"     only for characters; several actors: "flower: sad on ..."
    - Text: "0 GOTAS" on "nada" (top)     top | center | bottom
    - Transition out: match               cut match flash whip-* slide-* wipe-* iris zoom-in zoom-out (iris and wipe take a colour: iris #e0a030)
    - Sound: explosion on "trueno" (peak) any SFX preset; without `on` it lands on the cut into this scene
    - Music: 0 on "licencia"; 3 on "Por eso"   1 soft .. 3 full; stays until the next one. Without `on`, from the scene's start
    - Background: #101418
    - Hold: 2.0                           last scene only: seconds after the last word

Music is asked for once, in its own section, and `Music:` in the scenes writes its curve (none written: 1, then 2):

    ## Music
    - Mood: tension          `vectorframes music list`; or  none: why this video is better without it
    - Seed: 4                another melody. Optional, like Transpose (semitones), Bpm, Volume (dB) and Ending (resolve | cut)

An indented line continues the field above it. Any other field is a note.
"""

from __future__ import annotations

import math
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
from vectorframes.elements import Element, Group, Rect, Text, drawn
from vectorframes.elements import Path as Shape
from vectorframes.platforms import RAIL, SAFE, H, row
from vectorframes.shapes import flash

SHOTS = {"wide": 1.0, "medium": 1.15, "close": 1.5, "extreme": 2.2}
MOVES = ("push-in", "pull-out", "drift-left", "drift-right", "rise", "sink", "hold")
HITS = ("shake", "punch")
_DIRS = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}
TRANSITIONS = ("cut", "match", "flash", "iris", "zoom-in", "zoom-out", *(f"{k}-{d}" for k in ("whip", "slide", "wipe") for d in _DIRS))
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
    music: list[Cue] = field(default_factory=list)

    def get(self, name: str, default: str = "") -> str:
        return self.fields.get(name, default)

    @property
    def shot(self) -> str:
        return (self.get("shot") or "wide").split(" ")[0].lower().rstrip(",;.")

    @property
    def transition(self) -> str:
        return (self.get("transition out") or "cut").split(" ")[0].lower().rstrip(",;.")

    @property
    def offset(self) -> float:
        m = re.match(r"[+-]?\d*\.?\d+", self.get("offset"))
        return float(m.group()) if m else 0.0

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
    last = ""
    for line in re.sub(r"<!--.*?-->", "", markdown, flags=re.DOTALL).splitlines():
        h = _HEAD.match(line)
        if h:
            q = _QUOTE.search(h.group(3) or "")
            slug = re.sub(r"[^a-z0-9]+", "-", h.group(2).lower()).strip("-") or f"scene-{h.group(1)}"
            beats.append(Beat(int(h.group(1)), slug, q.group(1) if q else None))
            last = ""
        elif line.startswith("#"):
            if beats and not line.startswith("####"):
                beats.append(Beat(-1, "", None))  # a new section closes the last scene
        elif beats and (f := _FIELD.match(line)):
            last = f.group(1).strip().lower()
            beats[-1].fields[last] = f.group(2).strip()
        elif beats and last and line[:1].isspace() and line.strip():
            beats[-1].fields[last] += " " + line.strip()
    beats = [b for b in beats if b.n >= 0]
    for b in beats:
        b.camera, b.acting = _cues(b.get("camera")), _cues(b.get("acting"))
        b.text, b.sound, b.music = _cues(b.get("text")), _cues(b.get("sound")), _cues(b.get("music"))
    return beats


def parse_music(markdown: str) -> dict[str, str]:
    """The fields of `## Music`; {} when the storyboard does not decide."""
    text = re.sub(r"<!--.*?-->", "", markdown, flags=re.DOTALL)
    m = re.search(r"^##\s*Music\s*$(.*?)(?=^##\s|\Z)", text, flags=re.MULTILINE | re.DOTALL | re.IGNORECASE)
    rows = [f for line in (m[1] if m else "").splitlines() if (f := _FIELD.match(line))]
    out = {f[1].strip().lower(): f[2].strip() for f in rows if f[2].strip()}
    if m and not out and (plain := m[1].strip().lstrip("-* ")):
        out["mood"] = plain.splitlines()[0]  # "none: why", or only the name of the mood
    return out


def _label(what: str) -> str:
    """What is written on screen: without the quotes around it, and with the quotes that belong to it ("EA: «mayores oportunidades»")."""
    if len(what) > 1 and (what[0], what[-1]) in (('"', '"'), ("“", "”"), ("«", "»")):
        return what[1:-1]
    return m.group(1) if (m := _QUOTE.search(what)) else what


def _lines(text: str, width: float, size: float, weight: int, family: str) -> list[tuple[str, float, int, float]]:
    """(line, size, weight, measured width): as many lines as the width asks for; only a single word that does not fit is made smaller."""
    out: list[list] = []
    for word in text.split():
        if out and measure(f"{out[-1][0]} {word}", size, weight, family) <= width:
            out[-1][0] += f" {word}"
        else:
            out.append([word])
    k = min([1.0, *[width / measure(r[0], size, weight, family) for r in out]])
    return [(r[0], size * k, weight, measure(r[0], size * k, weight, family)) for r in out]


class Shot:
    """What a scene function receives: local time, resolved cues and the beat being drawn."""

    def __init__(self, board: Storyboard, beat: Beat) -> None:
        self.board, self.beat = board, beat
        self.start, self.end, self.duration = beat.start, beat.end, beat.end - beat.start
        self.text_style: dict[str, Any] = {}  # what this scene changes of look.TEXT_STYLE for its on-screen text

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
    def __init__(self, beats: list[Beat], words: list[Word], *, tail: float = 0.8, lead_actor: str | None = None,
                 music: dict[str, str] | None = None, folder: Path | None = None) -> None:
        self.beats, self.words = beats, words
        self.folder = folder                                  # of storyboard.md, where a written song lives
        self.music = music or {}
        self.lead = lead_actor
        self.draw: dict[str, Callable[[Shot], Any]] = {}
        hold = re.match(r"[\d.]+", beats[-1].get("hold")) if beats else None
        self.duration = round((words[-1].end if words else 0.0) + (float(hold.group()) if hold else tail), 3)
        self._resolve()

    @classmethod
    def load(cls, path: str | Path, words: list[Word], **kw: Any) -> Storyboard:
        md = Path(path).read_text(encoding="utf-8")
        return cls(parse(md), words, **{"music": parse_music(md), "folder": Path(path).parent, **kw})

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
                        b.start = round(min(max(t + 0.1, w - CUT_LEAD + b.offset), self.duration - 0.1), 4)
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
            errs += [f"{where}: music {c.what!r} is not an intensity: use 1, 2 or 3 (0, silence, needs `Silence: yes` under ## Music)" for c in b.music if c.what not in ("0", "1", "2", "3")]
            for c in b.camera + b.acting + b.text + b.sound + b.music:
                c.t = b.start
                if c.word:
                    try:
                        c.t = find_phrase(self.words, c.word, after=b.start - 0.01)[0]
                    except KeyError:
                        c.t = float("inf")
                    if c.t >= b.end:
                        errs.append(f"{where}: {c.word!r} is not said during this scene ({b.start:.2f}–{b.end:.2f} s)")
        if self.music and not errs:
            try:
                self.score()
            except ValueError as exc:
                errs.append(f"## Music: {exc}")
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

    def _curtains(self, k: int, w: int, h: int) -> list[Element]:
        """iris and wipe: a sheet of colour that covers the end of a scene and uncovers the next one."""
        b, out = self.beats[k], []
        d = b.end - b.start
        span = min(0.26, d * 0.4)
        for o, leaving in ((self.beats[k - 1] if k else None, False), (b if k + 1 < len(self.beats) else None, True)):
            kind, _, way = o.transition.partition("-") if o else ("", "", "")
            if kind not in ("iris", "wipe"):
                continue
            tint = next((c for c in (o.get("transition out") or "").replace(",", " ").split() if c.startswith("#")), "#14171d")
            name = f"vf_{kind}_{'out' if leaving else 'in'}"
            if kind == "wipe":
                dx, dy = _DIRS[way]
                far = lambda s, v, n: n / 2 + s * v * n * 1.02
                go = (lambda v, n: keys((d - span, far(-1, v, n)), (d, n / 2, "smooth"))) if leaving else (lambda v, n: keys((0, n / 2), (span, far(1, v, n), "smooth")))  # noqa: B023
                out.append(Rect(name, x=go(dx, w) if dx else w / 2, y=go(dy, h) if dy else h / 2, w=w + 4, h=h + 4, fill=tint))
                continue
            fx, fy = o.focus if leaving else b.focus
            r = math.hypot(max(fx, w - fx), max(fy, h - fy)) + 10
            tiny, wide = 0.012, 90 * r                                         # the sheet shrinks with its hole, so it starts far larger than the frame
            hole = f"M{-wide:.0f} {-wide:.0f}H{wide:.0f}V{wide:.0f}H{-wide:.0f}ZM{-r:.1f} 0A{r:.1f} {r:.1f} 0 0 0 {r:.1f} 0A{r:.1f} {r:.1f} 0 0 0 {-r:.1f} 0Z"
            s = keys((d - span, 1), (d - 0.034, tiny, "in")) if leaving else keys((0, tiny), (span, 1, "out"))
            on = Anim([Key(0, 0), Key(d - 0.035, 1, "hold")]) if leaving else Anim([Key(0, 1), Key(0.034, 0, "hold")])
            shown = Anim([Key(0, 0), Key(d - span, 1, "hold")]) if leaving else Anim([Key(0, 1), Key(span, 0, "hold")])
            out += [Shape(name, d=hole, x=fx, y=fy, scale_x=s, scale_y=s, fill=tint, rule="evenodd", opacity=shown), Rect(f"{name}_full", x=w / 2, y=h / 2, w=w + 4, h=h + 4, fill=tint, opacity=on)]
        return out

    def _texts(self, b: Beat, style: dict[str, Any], own_y: Any = None) -> list[Element]:
        """On-screen text. `style` (look.TEXT_STYLE, and `s.text_style` for one scene): size, weight, family, color, y (centre of the
        first line), x, align, tilt, plate (None = no plate), enter ("fade" | "cut" | "pop"), width (longer text is set in several
        lines, never shrunk; without it, all that the apps leave free at that height), leading, note (the words where a second, smaller level begins: a signature, a source), note_size,
        note_weight, delay (seconds after its word), until (local time at which it is removed). x and y may be an `Anim`: a text on a thing that moves.
        `own_y` is the y that this scene asked for: it wins over the place of "(bottom)" and "(center)"."""
        out: list[Element] = []
        enter = style.get("enter", "fade")
        for i, c in enumerate(b.text):
            label = _label(c.what)
            t0 = max(0.0, c.t - b.start - 0.04 + style.get("delay", 0.0))
            t1 = b.text[i + 1].t - b.start - 0.04 if i + 1 < len(b.text) else style.get("until")
            size, weight, family = style.get("size", 78), style.get("weight", 700), style.get("family", Text.family)
            note = style.get("note", "")
            if note and note not in label:
                raise StoryboardError(f"scene {b.n} ({b.id}): the note {note!r} is not in its text {label!r}")
            head, tail = (label.split(note, 1)[0], note + label.split(note, 1)[1]) if note else (label, "")
            small, light = style.get("note_size", round(size * 0.6)), style.get("note_weight", weight)
            y0 = own_y if own_y is not None else {"bottom": 1000, "center": 700}.get(c.note, style.get("y", 340))
            for low in (0, H):                                                 # beside the buttons of the apps the free part is narrower and not centred
                middle, free = row(low)
                width = style.get("width", free if style.get("align", "middle") == "middle" and "x" not in style else SAFE[2] - SAFE[0])
                rows = _lines(head, width, size, weight, family) + (_lines(tail, width, small, light, family) if tail else [])
                high = sum(r[1] for r in rows) * style.get("leading", 1.12) - size / 2
                if not isinstance(y0, (int, float)) or y0 + high <= RAIL[1]:
                    break
            soft = enter == "fade" and t0 > 0
            on = [Key(0, 1 if t0 <= 0 else 0)] + ([Key(t0, 0, "hold"), Key(t0 + 0.25, 1, "out")] if soft else [Key(t0, 1, "hold")] if t0 > 0 else [])
            if t1:
                on.append(Key(max(t1, on[-1].t + 0.01), 0, "hold"))
            x = style.get("x", middle)
            align = style.get("align", "middle")
            g = Group(f"vf_text{i}", x=x, y=y0, opacity=Anim(on) if len(on) > 1 else 1.0,
                      rotation=style.get("tilt", 0))
            y, before = 0.0, 0.0
            for k, (line, px, wt, wd) in enumerate(rows):
                if k:
                    y += (before + px) / 2 * style.get("leading", 1.12) + (px * 0.35 if px != before else 0)
                before = px
                if style.get("plate"):
                    g.add(Rect(f"vf_text{i}_p{k or ''}", x={"start": wd / 2, "end": -wd / 2}.get(align, 0), y=y, w=wd + px, h=px * 1.6, r=style.get("radius", 0), fill=style["plate"]))
                g.add(Text(f"vf_text{i}_t{k or ''}", y=y, text=line, size=px, weight=wt, family=family, align=align, fill=style.get("color", "#ffffff")))
            if enter == "pop":
                g.scale(pop_in(t0, dur=0.32, start=0.5 if t0 <= 0 else 0.0))
            out.append(g)
        return out

    def _placeholder(self, s: Shot) -> list[Element]:
        """A scene nobody has drawn: its own description as text. It is not a picture, so nothing can pass for one."""
        b = s.beat
        title = Text("vf_note", text=f"{b.n}. {b.id}: not drawn yet", x=90, y=520, size=52, weight=800, align="start", fill="#ffffff")
        out: list[Element] = [title]
        words, line, y = b.get("picture", "(no Picture in storyboard.md)").split(), "", 640
        for w in [*words, None]:
            if w is None or measure(f"{line} {w}", 38, 500) > 880:
                out.append(Text(f"vf_note{len(out)}", text=line, x=90, y=y, size=38, weight=500, align="start", fill="#aab4c0"))
                line, y = "", y + 56
            line = f"{line} {w}".strip()
            if y > 1400:
                break
        return out

    def build(self, *, width: int = 1080, height: int = 1920, fps: int = 30, background: str = "#151b24", captions: str | None = "clean",
              caption_options: dict[str, Any] | None = None, text_style: dict[str, Any] | None = None) -> Composition:
        comp = Composition(width=width, height=height, fps=fps, placeholders=[b.id for b in self.beats if b.id not in self.draw])
        for k, b in enumerate(self.beats):
            shot = Shot(self, b)
            made = (self.draw.get(b.id) or self._placeholder)(shot)
            els = drawn([made] if isinstance(made, Element) or callable(getattr(made, "element", None)) else made, round(b.end - b.start, 4))
            sc = Scene(b.id, round(b.end - b.start, 4), background=b.get("background", background).split(" ")[0])
            sc.add(self._camera(b, els, width, height), *self._texts(b, {**(text_style or {}), **shot.text_style}, shot.text_style.get("y")))
            if k and self.beats[k - 1].transition == "flash":
                sc.add(flash("vf_flash", width, height, 0.0))
            sc.add(*self._curtains(k, width, height))
            comp.add(sc)
        if captions and self.words:
            if captions == "dynamic":
                from vectorframes.dynamic_text import dynamic, scenes_of

                comp.overlay(*dynamic(self.words, scenes=scenes_of(comp, [b.id for b in self.beats if any(c.note not in ("bottom", "center") for c in b.text)]), until=comp.duration, **(caption_options or {})))
            else:
                comp.overlay(*caption_elements(self.words, captions, until=comp.duration, **(caption_options or {})))
        return comp

    def score(self):
        """The `Score` that `## Music` and the scenes' `Music:` describe, or None."""
        from vectorframes.music import FEELS, Score

        f = self.music
        mood = re.split(r"[\s,;:.(]", f.get("mood", "none").strip().lower(), maxsplit=1)[0]
        if mood in ("", "none", "no", "ninguna"):
            return None

        def number(name: str) -> float:
            if not (raw := f.get(name, "")):
                return 0.0
            if not (m := re.match(r"[+-]?\d+(?:\.\d+)?", raw)):
                raise ValueError(f"{name.capitalize()} {raw!r} is not a number")
            return float(m.group())

        # the user's rule: the music does not stop. A 0 plays as 1 unless the video asks for its silences in so many words
        quiet = 0 if f.get("silence", "").lower().startswith(("yes", "s\u00ed")) else 1
        parts = {round(c.t, 3): int(c.what) or quiet for b in self.beats for c in b.music}
        if not parts:
            parts = {0.0: 1, **{b.start: 2 for b in self.beats[1:2]}}
        elif min(parts) > 0:
            parts[0.0] = quiet
        rows = sorted(parts.items())
        curve = [(t, k) for i, (t, k) in enumerate(rows) if not i or rows[i - 1][1] != k]
        ending = re.split(r"\W", f.get("ending", "resolve").lower(), maxsplit=1)[0]
        name = ""
        if mood in FEELS:                                     # a band: big band of the thirties, 8 bits, a battle
            from vectorframes.bigband import BandScore

            return BandScore(mood, curve, bpm=number("bpm"), transpose=int(number("transpose")), seed=int(number("seed")) or 1, ending=ending, theme=f.get("theme", ""))
        if mood == "song":                                    # written by hand: song.md beside the storyboard
            from vectorframes import songfile

            mood, name = songfile.load((self.folder or Path()) / "song.md"), "song"
        return Score(mood, curve, bpm=number("bpm"), transpose=int(number("transpose")), seed=int(number("seed")) or 1, ending=ending, name=name)

    def sound_design(self, *, narration: str | Path | None = None, ambience: Any = None, **kw: Any):
        """SoundDesign with the storyboard's `Sound:` cues and its music (`music=None` leaves it out). Nothing else is added on its own: silence is a decision too."""
        from vectorframes.sound import SoundDesign

        if "music" not in kw:
            kw["music"] = self.score()
            if m := re.match(r"[+-]?\d+(?:\.\d+)?", self.music.get("volume", "")):
                kw.setdefault("music_db", float(m.group()))
        sd = SoundDesign(self.duration, narration=narration, words=self.words, ambience=ambience, **kw)
        for b in self.beats:
            for c in b.sound:
                sd.add(c.t, c.what, align=c.note if c.note in ("start", "peak", "end") else "start", duck=c.note != "loud")
        return sd
