"""A video in which nothing happens without its sound: one list of events moves the picture and writes the music. Needs numpy and Pillow.

    v = Pulse(Clock(112.5, 16), Song(...))
    v.on("latch", [8, 12, 14], "clack")              # beats, and what is heard
    v.sign(0, 8, ["¿CÓMO LEE UN", "*DISCO DURO*?"])   # opens on its beat, with its own sound
    @v.draw
    def picture(c, t): ... v.glow("latch", t) ...     # 1 in the hit, falling after it

The same names are used to draw and to sound, so that the two cannot come apart. `render` writes the MP4 (every frame in parallel), `check` lists
what a viewer would notice: events off the grid, long stretches where nothing happens, text that cannot be read in time, a loop that jumps.
"""

from __future__ import annotations

import bisect
import itertools
import math
import multiprocessing as mp
import os
import re
import subprocess
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from vectorframes import platforms
from vectorframes.pulse import hud, letters, synth
from vectorframes.pulse.canvas import MIX, PIXEL, SCALE, Canvas, Coarse
from vectorframes.pulse.clock import Clock, Spin
from vectorframes.pulse.song import Song

# The part of the canvas that the buttons and texts of TikTok, Reels and Shorts leave free, in its pixels.
SAFE = tuple(round(q / SCALE) for q in platforms.SAFE)        # (40, 96, 320, 416)
RIGHT = tuple(round(q / SCALE) for q in platforms.RAIL)       # (260, 280): from this x and below this y are the buttons of the app
FPS = 30


@dataclass(frozen=True)
class Event:
    t: float
    name: str
    sound: str = ""
    hz: float = 440.0
    gain: float = 1.0
    pan: float = 0.0
    length: float = 0.2


@dataclass(frozen=True)
class _Sign:
    kind: str
    a: float
    b: float
    data: dict


class Pulse:
    def __init__(self, clock: Clock, song: Song | None = None, *, theme: hud.Theme | None = None, line: str = "#120d24", handle: str = "", music: float = 1.0, effects: float = 1.0,
                 seed: int = 1, pixel: int = PIXEL, mix: float = MIX, language: str = "es") -> None:
        """pixel: size of the pixels of the picture in the 1080x1920 video (4 is the size of the style, chosen by the user; 3 is finer, 5, 6 and 8 larger); the letters are always of 3. mix: how much of
        each surface is dithered, 0 to 1. Both can change at any time: the picture is always drawn in the same 360x640 numbers."""
        self.clock, self.song, self.theme, self.line, self.handle = clock, song, theme or hud.Theme(), line, handle
        self.pixel, self.mixing = pixel, mix
        self.blank()                                                             # a size that does not fit is refused now
        self.music, self.effects, self.seed = music, effects, seed
        self.events: list[Event] = []
        self.times: dict[str, list[float]] = {}
        self.signs: list[_Sign] = []
        self._draw: Callable[[Canvas, float], None] | None = None
        self._over: Callable[[Canvas, float], None] | None = None
        self._blur: Callable[[float], int] = lambda t: 1
        self._sounds: list[Callable[[synth.Track], None]] = []
        self.letters = LETTERS                                                   # the signs of a video with scenes (pulse/film.py)
        self.balloons = ""                                                       # the style of all the balloons: "ficha", "comic"... (balloons.py)
        self.called: dict[str, str] = {}                                         # {id of who speaks: the name on the plate of their balloons}, "" for none
        self.parts: list[tuple[float, float, str, Callable]] = []
        self.above: Callable | None = None
        self._film = None
        self.language = language                                                 # of the usual names of `v.name`
        self.plain: set[str] = set()                                             # pieces that need no name: `v.known`
        self._places: dict[int, tuple[float, float]] = {}                         # where the card of each name goes, and which thing it follows
        self._chosen: dict[tuple, Any] = {}
        self._painted: list[tuple] = []

    # ------------------------------------------------------------------------- events
    def on(self, name: str, beats, sound: str = "", *, seconds: bool = False, step: int | list[int] | None = None, climb: bool = False, octave: int = 2, hz: float = 0.0,
           gain: float = 1.0, pan: float | list[float] = 0.0, length: float | None = None) -> list[float]:
        """Something happens at these beats (or seconds) and is heard. Returns the seconds.

        sound: a name of `synth.EVENTS`; "" = seen but silent, for what another sound already covers.
        step: note over the chord that sounds then (0, 2, 4, 7 belong to it); a list goes through them. climb: each one a note higher, as in a row of rewards.
        length: seconds, for sounds that travel (whoosh, swell, servo). `whoosh` and `swell` are placed so that their peak falls on the event.
        """
        if sound and sound not in synth.EVENTS:
            raise ValueError(f"no sound {sound!r}: use {', '.join(synth.EVENTS)}")
        ts = [float(b) if seconds else self.clock.at(b) for b in (beats if isinstance(beats, list | tuple | range | np.ndarray) else [beats])]
        scale = [0, 2, 4, 7, 9, 11, 14, 16, 18, 21]
        for i, t in enumerate(ts):
            if not -1e-6 <= t < self.clock.duration:
                raise ValueError(f"event {name!r} at {t:.2f} s is outside the video ({self.clock.duration:.2f} s)")
            s = scale[min(i, len(scale) - 1)] if climb else step[i % len(step)] if isinstance(step, list | tuple) else step or 0
            tone = hz or (self.song.hz(self.clock.to_beat(t) + 1e-6, s, octave) if self.song else 440 * 2 ** (s / 12))
            p = pan[i % len(pan)] if isinstance(pan, list | tuple) else pan
            self.events.append(Event(t, name, sound, tone, gain, p, self.clock.beat / 2 if length is None else length))
        self.times[name] = sorted([*self.times.get(name, []), *ts])
        return ts

    def sound(self, f: Callable[[synth.Track], None]):
        """Decorator for a sound that is not a list of hits (a motor, wind): it receives the track of effects."""
        self._sounds.append(f)
        return f

    def motor(self, spin: Spin, per_turn: int = 1, *, gain: float | Callable[[float], float] = 1.0, rasp: float = 0.0) -> None:
        """The voice of a machine that turns: its own hits per second, as a note. Under 16 a second it is silent, because there each hit is heard alone (`on`).

        gain: a number or a function of the seconds (it works harder, it stops). rasp: 0 a clean electric hum .. 1 a dirty exhaust, a saw in wood."""
        def add(tr: synth.Track) -> None:
            coarse = np.arange(0, self.clock.duration + 0.002, 0.002)
            turns = np.array([spin.turns(t) for t in coarse]) * per_turn
            at = np.arange(tr.n) / synth.SR
            phase = np.interp(at, coarse, turns)
            rate = np.interp(at, coarse, np.gradient(turns, 0.002))
            x = sum(np.sin(math.tau * h * phase) / h**0.8 * np.clip((5200 - rate * h) / 1200, 0, 1) for h in range(1, 15))
            if rasp:
                puff = np.exp(-6 * (phase % 1))                                   # each explosion is a puff of noise, never the same twice
                noise = synth.band(np.random.default_rng(self.seed + 77).uniform(-1, 1, tr.n), 500, 6500)
                x = np.tanh(x * (1 + 0.6 * rasp)) * (1 - 0.35 * rasp) + 5.0 * rasp * puff * noise
            force = np.interp(at, coarse, [gain(t) for t in coarse]) if callable(gain) else gain
            tr.a += (synth.band(x, 90, 4200) * np.clip((rate - 12) / 24, 0, 1) * 0.075 * force)[:, None]
        self._sounds.append(add)

    def _need(self, name: str) -> list[float]:
        if name not in self.times:
            raise KeyError(f"no event {name!r}: it has to be declared with v.on(...). There are: {', '.join(self.times) or 'none'}")
        return self.times[name]

    def since(self, name: str, t: float, *, wrap: bool = True) -> float:
        """Seconds since the last one. Before the first it counts from the previous turn of the loop, or gives infinity with wrap=False."""
        ts = self._need(name)
        i = bisect.bisect_right(ts, t + 1e-6)
        return t - ts[i - 1] if i else (t + self.clock.duration - ts[-1] if wrap and ts else math.inf)

    def until(self, name: str, t: float) -> float:
        """Seconds until the next one: to load a movement before its hit."""
        ts = self._need(name)
        i = bisect.bisect_right(ts, t + 1e-6)
        return ts[i] - t if i < len(ts) else ts[0] + self.clock.duration - t if ts else math.inf

    def count(self, name: str, t: float) -> int:
        """How many have happened."""
        return bisect.bisect_right(self._need(name), t + 1e-6)

    def glow(self, name: str, t: float, fall: float = 0.1) -> float:
        """1 at the hit, falling to a third every `fall` seconds: for light, squash, size."""
        return math.exp(-self.since(name, t) / fall)

    def shake(self, name: str, t: float, pixels: float = 3, fall: float = 0.09) -> tuple[float, float]:
        s = self.since(name, t)
        k = pixels * math.exp(-s / fall)
        return (k * math.cos(s * 95), k * math.sin(s * 118)) if k > 0.4 else (0.0, 0.0)

    # ------------------------------------------------------------------------- signs
    def _sign(self, kind: str, a: float, b: float, sound: str, gain: float, **data) -> None:
        if not 0 <= a < self.clock.beats or not a < b <= a + self.clock.beats:
            raise ValueError(f"sign from beat {a} to {b}: it has to begin inside 0..{self.clock.beats} and to last less than the video")
        self.signs.append(_Sign(kind, a, b, data))
        if sound:
            self.on(f"{kind}s", a, sound, step=7, gain=gain)

    def sign(self, a: float, b: float, lines: list[str], *, number: int | None = None, note: str = "", note_at: float | None = None, y: float | None = None, size: str = "big", sound: str = "pop", bare: bool = False) -> None:
        """The plate with what this part is about, from beat a to beat b. note: a second line that opens at beat note_at.
        With b after the last beat it stays through the loop: sign(63, 64 + 7.75, ...) opens at 63 and is already there in the first frame.
        y: its first line; without it, just under the tabs of the apps, which is the best place.
        bare: letters alone with a dark edge, no card: for a picture that must be seen whole. A line that is all in asterisks is then larger."""
        if note_at is not None and note_at < a:
            note_at += self.clock.beats
        self._sign("sign", a, b, sound, 0.5, lines=lines, number=number, note=note, note_at=note_at, y=y, size=size, bare=bare)
        if note and note_at is not None and note_at != a:
            self.on("notes", note_at % self.clock.beats, "blip", step=4, gain=0.3)

    def sign_y(self, s) -> float:
        """Where a sign begins, on the canvas: its top in a dithered video, the middle of its first line in one with scenes."""
        y = s.data["y"]
        return y if y is not None else SAFE[1] + (20 if self.parts else 2)

    def tag(self, a: float, b: float, text: str, at, to, *, note: str = "", colour: str = "", side: str = "", sound: str = "tick") -> None:
        """The name of a thing. at and to: a point of 360x640, or a function of the seconds that gives it (`lambda t: camera(t).point(1, 2, 0)`). note: what it does, in four words.
        to: the near edge of the card; in a video with scenes, its middle."""
        self._sign("tag", a, b, sound, 0.45, text=text, at=at, to=to, note=note, colour=colour, side=side)

    def name(self, a: float, b: float, what, text: str = "", *, note: str | None = None, to=None, sound: str = "tick") -> None:
        """What is this? A white dot on the thing, a line, and its name with what it does; it follows the thing while it moves (pulse/names.py).

        what: a piece of `Body` ("red", "platelet:3"), which already has its usual name and finds the place of its card alone; or a point or a function of the seconds, with `text` and `to`."""
        from vectorframes.pulse import names

        if isinstance(what, str):
            usual = ("", "") if text and note is not None else names.default(self, what) if not text or names.of(what)[0] in names.KNOWN["en"] else ("", "")
            text, note = text or usual[0], usual[1] if note is None else note
        elif not text or to is None:
            raise ValueError("v.name of a point needs its text and `to`, the middle of the card: v.name(4, 8, (520 / 3, 1200 / 3), \"RODILLA\", to=(250, 300))")
        self._sign("tag", a, b, sound, 0.45, text=text, at=what, to=to, note=note or "", colour="", side="")

    def known(self, *kinds: str) -> None:
        """Pieces that a sign, a voice or the drawing itself already explains: `check` does not ask for their name."""
        self.plain |= set(kinds)

    def shout(self, a: float, text: str, at, *, colour: str = "", life: float = 0.45, size: str = "big") -> None:
        """A word of comic over a hit. It makes no sound: the hit does."""
        self._sign("shout", a, min(a + life / self.clock.beat, self.clock.beats), "", 0, text=text, at=at, colour=colour, life=life, size=size)

    def say(self, a: float, b: float, text: str, at, *, to: tuple[float, float] | None = None, sound: str = "bubble", style: str = "", name: str | None = None) -> None:
        """A character speaks. at: in a video with scenes, the id of who speaks ("leo"), or of any element: the balloon finds its place, the tail follows the head and the mouth moves.
        Or where the tail points (the top of its head, in 360x640), a function of the seconds, or a piece of `Body` ("platelet:3").
        to: in a video with scenes, the middle of the balloon, when over the head there is no room.
        style: how it looks in a video with scenes (vectorframes/balloons.py); `v.balloons = "comic"` is for all of them. name: for the plate, if the id is not their name; `v.called = {"boss": "La empresa"}` says it once for all."""
        self._sign("say", a, b, sound, 0.5, text=text, at=at, to=to, style=style, name=name)

    def draw(self, f):
        """Decorator: f(canvas, seconds) paints the picture. The signs go on top."""
        self._draw = f
        return f

    def over(self, f):
        """Decorator: what goes above the picture and under the signs without taking part in the blur (counters, badges)."""
        self._over = f
        return f

    def blur(self, f):
        """Decorator: f(seconds) gives how many moments are mixed in the frame (1 = sharp). Use it when the machine is too fast to be seen."""
        self._blur = f
        return f

    # ------------------------------------------------------------------------- sharp scenes with pixels inside (pulse/film.py)
    def scene(self, a: float, b: float, background: str = "#ffffff"):
        """Decorator: f(s) returns the elements of a sharp 1080x1920 scene from beat a to beat b. With scenes there is no @v.draw: pixels go in `s.pixels(id, draw)`."""
        if not 0 <= a < b <= self.clock.beats:
            raise ValueError(f"scene from beat {a} to {b}: it has to fit in 0..{self.clock.beats}")

        def keep(f):
            self.parts.append((a, b, background, f))
            self._film = None
            return f
        return keep

    def overlay(self, f):
        """Decorator: f(s) returns elements that go above every scene, in seconds of the video."""
        self.above, self._film = f, None
        return f

    @property
    def film(self):
        """The Composition of the scenes, or None in a video that is all pixels."""
        if self._film is None and self.parts:
            from vectorframes.pulse import film

            self._film = film.build(self)
        return self._film

    def painted(self, draw: Callable[[Canvas, float], None], t: float, sharp: bool = False) -> np.ndarray:
        """What `draw` paints at a moment, one value per pixel of its own."""
        return self.painting(draw, t, sharp)[0]

    def painting(self, draw: Callable[[Canvas, float], None], t: float, sharp: bool = False) -> tuple[np.ndarray, list[tuple]]:
        """The same, with where its pieces are (`Canvas.marks`). The last ones are kept: a name asks for the picture that has just been painted."""
        for d, when, fine, *kept in self._painted:
            if d is draw and fine == sharp and abs(when - t) < 1e-5:
                return kept[0], kept[1]
        c = Canvas(line=self.line, mix=self.mixing) if sharp else self.blank()
        draw(c, t)
        marks = c.marks
        if isinstance(c, Coarse) and c.late:                                      # letters stay fine, over pixels that are not
            c = c.fine()
        marks = [*marks, *[("_text", (k, text), (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) / 2 + 4) for k, (text, (x0, y0, x1, y1)) in enumerate(c.texts)]]      # a name does not cover what is written
        self._painted = [*self._painted[-3:], (draw, t, sharp, c.image(), marks)]
        return self._painted[-1][3], marks

    def open_signs(self, now: float):
        """The signs that are seen at a moment, with the seconds since they opened and until they close."""
        for s in self.signs:
            t = now + self.clock.duration if now < self.clock.at(s.a) - 1e-6 and s.b > self.clock.beats else now
            a, b = self.clock.at(s.a), self.clock.at(s.b)
            if a - 1e-6 <= t < b - 1e-6:
                yield s, t - a + (0.35 if s.a == 0 else 0), b - t                # what is there from the start is already open: the first frame is the cover

    def _signs(self, c: Canvas, now: float) -> None:
        at = lambda p: p(now) if callable(p) else p
        from vectorframes.pulse import names

        for s, since, left in self.open_signs(now):
            d, t = s.data, now + self.clock.duration if now < self.clock.at(s.a) - 1e-6 else now
            if s.kind == "sign":
                n = None if d["note_at"] is None else t - self.clock.at(d["note_at"])
                hud.plate(c, d["lines"], self.sign_y(s), since, self.theme, number=d["number"], note=d["note"], note_since=n, until=left, size=d["size"], bare=d["bare"])
            elif s.kind == "tag":
                p, to = names.target(self, s, d["at"], now), names.place(self, s, now)
                if p is None:
                    continue
                if d["to"] is None:                                              # the middle of the card, and `label` asks for its near edge
                    to = (to[0] + names.size(self, d["text"], d["note"])[0] / 2 * (1 if to[0] < p[0] else -1), to[1])
                hud.label(c, d["text"], names.rim(p, to), to, since, self.theme, colour=d["colour"], until=left, side=d["side"], note=d["note"])
            elif s.kind == "shout":
                x, y = at(d["at"])
                hud.shout(c, d["text"], x, y, since, self.theme, life=d["life"], colour=d["colour"], size=d["size"])
            else:
                if p := names.target(self, s, d["at"], now):
                    hud.balloon(c, d["text"], p[0], p[1] - p[2], since, self.theme, until=left)

    # ------------------------------------------------------------------------- pictures
    def blank(self) -> Canvas:
        """An empty canvas like those that the video is drawn on: for a background that is drawn only once."""
        return Canvas(line=self.line, mix=self.mixing) if self.pixel == SCALE else Coarse(self.pixel, line=self.line, mix=self.mixing)

    def canvas(self, t: float, *, sharp: bool = False) -> Canvas:
        if self._draw is None:
            raise RuntimeError("nothing draws this video: decorate a function (canvas, seconds) with @v.draw")
        n = 1 if sharp else max(1, int(self._blur(t)))
        c = self.blank()
        self._draw(c, t)
        if n > 1:
            total = np.clip(c.px, 0, 255)
            for k in range(1, n):
                o = self.blank()
                self._draw(o, t + k / n * 0.8 / self.clock.fps)
                total = total + np.clip(o.px, 0, 255)
            c.px = total / n
        if isinstance(c, Coarse):
            c = c.fine()
        if self._over:
            self._over(c, t)
        self._signs(c, t)
        if self.handle:
            hud.write(c, self.handle, SAFE[0] + 4, SAFE[3] - 12, self.theme.light, outline=self.theme.dark, alpha=0.8)
        return c

    def image(self, t: float, scale: int = SCALE):
        from PIL import Image

        if self.film:
            from vectorframes.pulse import film

            return film.frame(self, t, scale / SCALE)
        if scale == SCALE:
            return Image.fromarray(self.canvas(t).full())
        if self.pixel % SCALE:                                                   # smaller than the video, its pixels cannot all be equal: average them, do not drop some
            return Image.fromarray(self.canvas(t).full()).resize((360 * scale, 640 * scale), Image.Resampling.BOX)
        im = Image.fromarray(self.canvas(t).image())
        return im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST) if scale != 1 else im

    def sheet(self, out: str | Path, *, times: list[float] | None = None, beats: list[float] | None = None, columns: int = 6, scale: int = 1) -> Path:
        """Frames side by side with their beat, to look at them. Without times, one per beat of the whole video in several pages is better: see `sheets`."""
        from PIL import Image, ImageDraw

        times = [self.clock.at(b) for b in beats] if beats is not None else times or []
        w, h = 360 * scale, 640 * scale
        rows = math.ceil(len(times) / columns)
        im = Image.new("RGB", (columns * (w + 6), rows * (h + 18)), "#808080")
        d = ImageDraw.Draw(im)
        for i, frame in enumerate(self._map(_small, [(t, scale) for t in times])):
            x, y = i % columns * (w + 6), i // columns * (h + 18)
            im.paste(Image.frombytes("RGB", (w, h), frame), (x, y + 16))
            d.text((x + 3, y + 2), f"beat {self.clock.to_beat(times[i]):.2f}   {times[i]:.2f} s", fill="#000000")
        out = Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        im.save(out)
        return out

    def sheets(self, folder: str | Path, *, per_beat: float = 1.0) -> list[Path]:
        """The whole video in pages of 24 moments."""
        n, folder = round(self.clock.beats * per_beat), Path(folder)
        for old in folder.glob("beats_*.png"):
            old.unlink()
        phase = (0.1, 0.6, 0.35, 0.85)                                            # not always the same part of the beat: what repeats on each beat would look frozen
        bs = [(i + phase[i % 4]) / per_beat for i in range(n)]
        return [self.sheet(folder / f"beats_{k // 24 + 1}.png", beats=bs[k:k + 24], columns=8) for k in range(0, n, 24)]

    def _map(self, f, jobs: list, together: int = 2):
        """In parallel where the system can copy this process (Linux, macOS); one by one elsewhere."""
        global _VIDEO
        _VIDEO = self
        self.film                                                                 # built once, before this process is copied  # noqa: B018
        from vectorframes.pulse import names

        names.settle(self)
        cores = os.cpu_count() or 1
        if cores < 2 or len(jobs) < 4 or "fork" not in mp.get_all_start_methods():
            yield from map(f, jobs)
            return
        with mp.get_context("fork").Pool(cores) as pool:
            yield from pool.imap(f, jobs, chunksize=together)

    def _frames(self, times: list[float], scale: int) -> Iterator[bytes]:
        """The frames as bytes, in order. In sharp scenes, those that only differ in their signs (drawings held at 8 per second) are drawn together."""
        if not self.film:
            yield from self._map(_small, [(t, scale) for t in times])
            return
        runs: list[tuple[list[float], int, str]] = []
        for t, svg in zip(times, self._map(_scene, times), strict=True):
            if runs and svg == runs[-1][2] and len(runs[-1][0]) < 8:
                runs[-1][0].append(t)
            else:
                runs.append(([t], scale, svg))
        for many in self._map(_held, runs, 5):                                   # neighbours share what does not move
            yield from many

    # ------------------------------------------------------------------------- sound
    def mix(self) -> np.ndarray:
        """Music and events, (n, 2). The events are above the music and in its key."""
        effects, music = self.stems()
        return self._master(effects + music)

    def balance(self) -> str:
        """The music against the sounds of the action, in the band where their hits are told apart."""
        effects, music = self.stems()
        if not (effects.any() and music.any()):
            return "balance: there is no music or no sound of action to compare"
        over = 10 * math.log10(sum((synth.band(music[:, c], 900, 3000) ** 2).sum() for c in (0, 1)) / sum((synth.band(effects[:, c], 900, 3000) ** 2).sum() for c in (0, 1)))
        verdict = "the hits may be buried: fewer bell or lead, or Song(volume=0.8)" if over > MUSIC_OVER else "the hits are heard"
        return f"balance: music over the action at 900-3000 Hz {over:+.1f} dB (at most {MUSIC_OVER:+.0f}): {verdict}"

    def stems(self) -> tuple[np.ndarray, np.ndarray]:
        """(sounds of the action, music as it goes into the mix), each (n, 2)."""
        tr = synth.Track(self.clock.duration)
        cache: dict[tuple, np.ndarray] = {}
        for i, e in enumerate(sorted(self.events, key=lambda e: e.t)):
            if not e.sound:
                continue
            key = (e.sound, round(e.hz, 1), round(e.length, 3), i % 3)              # three takes of each: no two in a row are the same
            if key not in cache:
                cache[key] = synth.EVENTS[e.sound](e.hz, e.length, np.random.default_rng(self.seed * 1000 + len(cache)))
            x = cache[key]
            early = int(len(x) * synth.ENDS[e.sound]) if e.sound in synth.ENDS else 0
            tr.put(x, e.t - early / synth.SR, 0.42 * e.gain * LEVEL.get(e.sound, 1.0), e.pan)
        for f in self._sounds:
            f(tr)
        tr.room(0.08, 0.5, seed=9)
        x = tr.a * self.effects
        if not self.song:
            return x, np.zeros_like(x)
        m, _ = self.song.render()
        loud = np.sqrt(synth.band((x**2).sum(1), 0, 12).clip(0))                     # the music steps back a little under a strong event
        return x, m * self.music * 0.8 * (1 - 0.45 * np.clip(loud * 2.2, 0, 1))[:, None]

    @staticmethod
    def _master(x: np.ndarray) -> np.ndarray:
        """Tone and strength of the whole. The body of a phone plays little under 150 Hz, so the detail over 900 Hz has to carry the hits. Only the peaks are rounded."""
        out = np.stack([y + 0.75 * synth.band(y, 900, 9000) - 0.3 * synth.band(y, 0, 55) for y in x.T], axis=1)
        rms = math.sqrt(float((out**2).mean())) or 1.0
        out *= 0.13 / rms
        loud = np.abs(out)
        knee = 0.6
        return np.sign(out) * np.where(loud < knee, loud, knee + (1 - knee) * np.tanh((loud - knee) / (1 - knee)))

    def export_audio(self, out: str | Path, *, loudness: float = -14.0) -> Path:
        from vectorframes.sound import _constant_gain, _ffmpeg

        out = Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        wav = out.with_suffix(".mix.wav")
        write_wav(wav, self.mix())
        codec = {".m4a": ["-c:a", "aac", "-b:a", "256k"], ".mp3": ["-c:a", "libmp3lame", "-q:a", "2"]}.get(out.suffix.lower(), [])
        subprocess.run([_ffmpeg(), "-v", "error", "-y", "-i", str(wav), "-af", _constant_gain(wav, loudness), "-ar", str(synth.SR), *codec, str(out)], check=True)
        wav.unlink()
        return out

    # ------------------------------------------------------------------------- output
    def render(self, out: str | Path, *, audio: str | Path | None = None, start: float = 0.0, end: float | None = None, crf: int = 15, draft: bool = False) -> Path:
        """The MP4 in 1080x1920. A part of it with start and end (seconds). A draft is a test: half the frames per second, and small pixels drawn once and enlarged by ffmpeg (about four times faster)."""
        from vectorframes.sound import _ffmpeg

        out = Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        track = Path(audio) if audio else self.export_audio(out.with_suffix(".wav"))
        fps = max(1, self.clock.fps // 2) if draft else self.clock.fps
        part = out.with_stem(out.stem + "_part")                                 # a render that is interrupted must not look like a finished video
        out.unlink(missing_ok=True)
        first, last = round(start * fps), min(self.clock.frames, round((self.clock.duration if end is None else end) * fps))
        up = SCALE if draft else (1 if self.pixel % SCALE or self.film else SCALE)                                    # pixels that are not a multiple of the small ones arrive already large
        cmd = [_ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{1080 // up}x{1920 // up}", "-r", str(fps), "-i", "-", "-ss", str(first / fps), "-i", str(track),
               "-vf", f"scale=iw*{up}:ih*{up}:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast" if draft else "medium", "-crf", str(crf), "-tune", "animation",
               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "256k", "-t", str((last - first) / fps), "-movflags", "+faststart", str(part)]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        began, told = time.monotonic(), {round((last - first) * k / 10) for k in range(1, 10)} if last - first > 300 else set()
        try:
            for done, raw in enumerate(self._frames([i / fps for i in range(first, last)], SCALE // up), 1):
                p.stdin.write(raw)
                if done in told:
                    spent = time.monotonic() - began
                    print(f"  {done} of {last - first} frames, {spent / 60:.1f} min; about {spent / done * (last - first - done) / 60:.0f} min more", flush=True)
        except BrokenPipeError:
            pass
        finally:
            p.stdin.close()
        if p.wait():
            raise RuntimeError("ffmpeg could not write the video (its message is above)")
        part.replace(out)
        if not audio:
            track.unlink(missing_ok=True)
        return out

    def _stray(self, e: Event) -> float:
        """Seconds from an event to the nearest sixteenth or triplet; in a fast run of the same event, to the even division that it follows."""
        near = min((abs(t - e.t) for t in self.times[e.name] if abs(t - e.t) > 1e-6), default=9.0) / self.clock.beat
        b = e.t / self.clock.beat
        return min(abs(b * n - round(b * n)) / n for n in (4, 6, *([round(1 / near)] if near < 0.2 else []))) * self.clock.beat

    def _whole(self, t: float) -> np.ndarray:
        return (np.array(self.image(t, 1)) if self.film else self.canvas(t).image()).astype(float)

    def gif(self, out: str | Path, *, start: float = 0.0, end: float | None = None, width: int = 360, fps: float = 100 / 6, colors: int = 96) -> Path:
        """A part of the video as an animated GIF. With the pixels of the style (4) they stay whole in 270 and 540 of width; with 3, in 360."""
        from vectorframes.sound import _ffmpeg

        out = Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        end = self.clock.duration if end is None else min(end, self.clock.duration)
        delay = max(2, round(100 / fps))
        up = 1 if self.pixel % SCALE else SCALE
        p = subprocess.Popen([_ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{1080 // up}x{1920 // up}", "-framerate", f"100/{delay}", "-i", "-", "-filter_complex",
                              f"scale={width}:-1:flags={'neighbor' if width % 180 == 0 and up == SCALE else 'area'},split[a][b];[a]palettegen=max_colors={colors}[p];[b][p]paletteuse=dither=none:diff_mode=rectangle",
                              "-loop", "0", str(out)], stdin=subprocess.PIPE)
        for raw in self._map(_small, [(start + i * delay / 100, SCALE // up) for i in range(max(1, round((end - start) * 100 / delay)))]):
            p.stdin.write(raw)
        p.stdin.close()
        if p.wait():
            raise RuntimeError("ffmpeg could not write the GIF (its message is above)")
        return out

    def check(self) -> list[str]:
        """What a viewer would notice. An empty list says that nothing measurable is wrong, not that it is good."""
        ck, out = self.clock, []
        heard = [e for e in self.events if e.sound]
        off = [e for e in heard if self._stray(e) > 0.012]
        if off:
            out.append(f"off the beat: {len(off)} of {len(heard)} sounds are more than 12 ms from the grid (first: {off[0].name!r} at {off[0].t:.2f} s)")
        seen = sorted({0.0, ck.duration, *(e.t for e in self.events)})
        gap, at = max((b - a, a) for a, b in itertools.pairwise(seen))
        if gap > 4 * ck.beat + 1e-6:
            out.append(f"nothing happens for {gap:.1f} s from {at:.1f} s: these videos do something on nearly every beat")
        mute = sorted({e.name for e in self.events if not e.sound})
        if mute:
            out.append(f"seen but silent: {', '.join(mute)} (right only if another sound covers them)")
        for s in self.signs:
            text = " ".join([*s.data.get("lines", []), s.data.get("text", ""), s.data.get("note") or ""]).replace("*", "").strip()
            need, have = 0.35 + 0.055 * len(text), ck.at(s.b - s.a)
            if s.kind != "shout" and have < need:
                out.append(f"{text!r} is on screen {have:.1f} s and needs about {need:.1f} s to be read")
        out += self.covered()
        if self.film:
            from vectorframes.anchor import people_notes

            out += people_notes(self.film) + self._over_people()
        from vectorframes.pulse import names

        out += names.problems(self)
        a, b, c, d = (self._whole(t) for t in (0.0, ck.duration - 1 / ck.fps, 1 / ck.fps, ck.duration - 2 / ck.fps))
        seam, usual = float(np.abs(a - b).mean()), float(np.abs(a - c).mean() + np.abs(b - d).mean()) / 2
        near = [float(np.abs(self._whole(t) - self._whole(t - 1 / ck.fps)).mean()) for t in map(ck.at, (1, 2, ck.beats - 2, ck.beats - 1))] if seam > max(5.0, 3 * usual) else [seam]
        if seam > 1.5 * float(np.median(near)):                                  # what hits on every beat may hit on beat 0 too
            keep, self.signs = self.signs, []
            try:
                rest = float(np.abs(self._whole(0.0) - self._whole(ck.duration - 1 / ck.fps)).mean())
            finally:
                self.signs = keep
            why = f"The signs are what changes: open the first one before the end, as in sign({ck.beats - 1}, {ck.beats} + 7.75, ...)" if rest < seam / 2 else "End as it begins, and do not move the whole picture on beat 0"
            out.append(f"the loop jumps: last and first frame differ {seam:.1f} (two frames in a row around it: {usual:.1f}). {why}")
        return out

    def covered(self) -> list[str]:
        """The words that TikTok, Reels or Shorts would hide under their interface (platforms.py)."""
        from vectorframes.pulse import names

        ck, out = self.clock, names.outside(self) if self.film else []
        for s in list(self.signs):
            if s.kind == "shout":                                                 # a blow of half a second, on the thing that is hit
                continue
            if self.film:                                                         # names are checked with what they name
                out += self._covered(s) if s.kind != "tag" else []
                continue
            t = min(ck.at(s.a) + 0.4, ck.at(s.b) - 0.08) % ck.duration
            c = Canvas(line=self.line)
            keep, self.signs = self.signs, [s]
            try:
                self._signs(c, t)
            finally:
                self.signs = keep
            for text, (x0, y0, x1, y1) in c.texts:
                if why := platforms.hidden((x0, y0, x1, y1), 360, 640):
                    out.append(f"{text!r} leaves the safe area at beat {s.a:g} (box {x0},{y0} to {x1},{y1} of 360x640; safe {SAFE}, and under y {RIGHT[1]} left of {RIGHT[0]}): {why} of the app")
        if self.film:
            from vectorframes.layout import text_boxes

            for sc, (a, b) in zip(self.film.scenes, self.film.windows(), strict=True):       # and what the scenes themselves write: a card, a board
                times, seen = [(b - a) * (k + 0.5) / 6 for k in range(6)], {}
                for t in times:
                    for q in text_boxes(sc.elements, t):
                        if 0 < q.x1 and q.x0 < 1080 and 0 < q.y1 and q.y0 < 1920 and q.px > 20:
                            seen.setdefault(q.id, []).append((platforms.hidden((q.x0, q.y0, q.x1, q.y1), slack=12), q, t))
                for found in seen.values():
                    bad = [f for f in found if f[0]]
                    if len(bad) * 2 > len(found):                                 # a word that passes by is not one that has to be read there
                        why, q, t = bad[0]
                        out.append(f"{q.text!r} leaves the safe area at beat {ck.to_beat(a + t):.1f}: {platforms.WHERE[why]} (it is at x {q.x0:.0f}-{q.x1:.0f}, y {q.y0:.0f}-{q.y1:.0f} of 1080x1920)")
        written: dict[str, str] = {}
        for beat in range(1, ck.beats, 2) if self.film or self._draw else ():       # and what is written among the pixels: a number, a unit
            for kind, who, x, y, r in names.marks(self, ck.at(beat)):
                if kind == "_text" and r > 4 and (why := platforms.hidden((x - r + 4, y - 4, x + r - 4, y + 4), 360, 640)):
                    written.setdefault(re.sub(r"[\d.,]+", "0", who[1]), f"{who[1]!r}, written by the drawing, leaves the safe area at beat {beat}: {platforms.WHERE[why]} (its middle is at {x * 3:.0f}, {y * 3:.0f} of 1080x1920)")
        return [*out, *written.values()]

    def _over_people(self) -> list[str]:
        """The signs and balloons that cover a face, or the card that somebody presents."""
        from vectorframes.anchor import under
        from vectorframes.layout import text_boxes
        from vectorframes.pulse import film

        ck, out, keep = self.clock, {}, self.signs
        for s in keep:
            if s.kind == "shout":                                                 # a blow of half a second
                continue
            self.signs = [s]
            try:
                for u in (0.4, 0.8):
                    now = (ck.at(s.a) + u * ck.at(s.b - s.a)) % ck.duration
                    boxes = [(b.x0, b.y0, b.x1, b.y1) for b in text_boxes(film.signs(self, now), 0.0)]
                    sc, start = next((sc, a) for sc, (a, b) in zip(self.film.scenes, self.film.windows(), strict=True) if a <= now < b + 1e-6)
                    words = str(s.data.get("text") or " ".join(s.data.get("lines", []))).replace("*", "").replace("\n", " ")
                    for kind, name in under(sc, boxes, now - start):
                        out.setdefault((s.a, name), f"{words!r} (beat {s.a:g}) covers the {'face of' if kind == 'face' else 'card'} {name!r}: " + ("write the id of who speaks in place of the point, v.say(a, b, text, \"leo\"), and it finds its place" if s.kind == "say" else "make the person smaller, or move the sign"))
            finally:
                self.signs = keep
        return [*out.values()]

    def _covered(self, s: Any) -> list[str]:
        """The words of a sign of a video with scenes that an app would cover, measured where they are drawn."""
        from vectorframes.layout import text_boxes
        from vectorframes.pulse import film

        ck, bad = self.clock, {}
        keep, self.signs = self.signs, [s]
        try:
            for u in (0.3, 0.6, 0.9):                                            # what points at a thing moves with it; the last one has the note too
                now = (ck.at(s.a) + u * ck.at(s.b - s.a)) % ck.duration
                for b in text_boxes(film.signs(self, now), 0.0):
                    if why := platforms.hidden((b.x0, b.y0, b.x1, b.y1), slack=12):
                        bad.setdefault(b.text, f"{b.text!r} leaves the safe area at beat {s.a:g}: {platforms.WHERE[why]} (it is at x {b.x0:.0f}-{b.x1:.0f}, y {b.y0:.0f}-{b.y1:.0f} of 1080x1920)")
        finally:
            self.signs = keep
        return [*bad.values()]

    def facts(self) -> str:
        heard = [e for e in self.events if e.sound]
        return (f"{self.clock.duration:.2f} s, {self.clock.bars} bars at {self.clock.bpm:g} bpm, {self.clock.frames} frames; {len(heard)} sounds in the picture "
                f"({len(heard) / self.clock.duration:.1f} per second), {len(self.signs)} signs; music: {self.song.name if self.song else 'none'}")


LETTERS = "'Rounded Mplus 1c', 'M PLUS Rounded 1c', Nunito, Inter, sans-serif"
MUSIC_OVER = 6.0      # dB: over this, the music hides the ticks and clacks of the action
# Loudness of each sound, so that gain=1 is the same importance for all of them.
LEVEL = {"tick": 0.5, "pop": 0.8, "blip": 0.5, "coin": 0.55, "zap": 0.6, "whoosh": 0.6, "swell": 0.55, "servo": 0.4, "scratch": 0.6, "boom": 1.5, "thump": 1.2, "wrong": 0.5, "hat": 0.5, "bell": 0.7, "bang": 1.1, "chop": 0.9, "splash": 0.6}
_VIDEO: Pulse | None = None


def _scene(t: float) -> str:
    from vectorframes.pulse import film

    return film.scene_svg(_VIDEO, t)


def _held(job: tuple[list[float], int, str]) -> list[bytes]:
    from vectorframes.pulse import film

    return [np.array(im).tobytes() for im in film.held(_VIDEO, job[0], job[1] / SCALE, job[2])]


def _small(job: tuple[float, int]) -> bytes:
    t, scale = job
    return np.array(_VIDEO.image(t, scale)).tobytes()


def write_wav(path: str | Path, x: np.ndarray) -> Path:
    import wave

    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(synth.SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    return Path(path)


__all__ = ["LEVEL", "SAFE", "Event", "Pulse", "letters", "write_wav"]
