"""Sound design for videos: place procedural SFX on the timeline and mix them with the narration.

Techniques used by motion designers, all deterministic:

* **Peak alignment** — a whoosh/riser is placed so its loudest point (or its end) lands exactly on the cut.
* **Round-robin** — repeated cues get a new seed and a small pitch offset, so no two hits sound identical.
* **Ladders** — consecutive rewards (checks, pops, items) climb a major scale: the classic "dopamine" build.
* **Space** — cues are panned from the on-screen position of what they accompany; a stereo ambience bed
  fills the background; sidechain ducking keeps the voice in front.
* **Master** — soft limiter on the mix; final loudness to -14 LUFS (TikTok/Reels/Shorts) when encoded.
"""

from __future__ import annotations

import math
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from vectorframes import sfx
from vectorframes.audio import _ffmpeg

SR = 48000
MAJOR = (0, 2, 4, 5, 7, 9, 11, 12, 14, 16)


@dataclass
class Cue:
    t: float                    # seconds on the video timeline
    sound: str | dict           # preset id or full SFX document
    gain: float = 1.0           # linear
    pan: float = 0.0            # -1 .. 1
    align: str = "start"        # start | peak | end  (which point of the sound lands on t)
    tweaks: dict[str, Any] = field(default_factory=dict)  # sfx.preset(...) kwargs: seed, pitch, length, reverb
    duck: bool = True           # attenuated while the narrator speaks


@dataclass
class Ambience:
    """Evolving stereo pad + air: a low, slowly breathing bed under the whole video."""
    root_hz: float = 55.0
    level: float = 0.06
    brightness: float = 0.35    # 0 dark .. 1 bright
    seed: int = 7


class SoundDesign:
    def __init__(self, duration: float, *, narration: str | Path | None = None, narration_gain: float = 1.0,
                 ambience: Ambience | None = None, duck_db: float = -7.0, words: list | None = None) -> None:
        self.duration = duration
        self.narration = narration
        self.narration_gain = narration_gain
        self.ambience = ambience
        self.duck_db = duck_db
        self.words = words or []
        self.cues: list[Cue] = []
        self._rr: dict[str, int] = {}

    # -- authoring ------------------------------------------------------------
    def add(self, t: float, sound: str | dict, *, gain: float = 1.0, pan: float = 0.0, align: str = "start",
            duck: bool = True, vary: bool = True, **tweaks: Any) -> Cue:
        """Add a cue. With `vary`, repeated presets get round-robin seed/pitch variations."""
        if vary and isinstance(sound, str):
            k = self._rr.get(sound, 0)
            self._rr[sound] = k + 1
            if k:
                tweaks.setdefault("seed", 1000 + k * 37)
                tweaks.setdefault("pitch", (-0.6, 0.5, -0.3, 0.8, 0.2)[k % 5])
        c = Cue(t, sound, gain, max(-1.0, min(1.0, pan)), align, tweaks, duck)
        self.cues.append(c)
        return c

    def ladder(self, times: list[float], sound: str, *, start: int = 0, gain: float = 1.0, pans: list[float] | None = None,
               **tweaks: Any) -> list[Cue]:
        """Rewards that climb a major scale (each one a step higher)."""
        out = []
        for i, t in enumerate(times):
            out.append(self.add(t, sound, gain=gain, pan=(pans[i] if pans else 0.0), vary=False,
                                pitch=MAJOR[(start + i) % len(MAJOR)] + 12 * ((start + i) // len(MAJOR)),
                                seed=500 + i, **tweaks))
        return out

    def transition(self, t: float, *, kind: str = "whoosh", gain: float = 0.9, direction: float = 1.0) -> Cue:
        """Whoosh whose peak lands on the cut at `t`, moving across the stereo field."""
        return self.add(t, kind, gain=gain, pan=0.35 * direction, align="peak")

    def build_up(self, t: float, *, gain: float = 0.7, length: float = 1.0) -> Cue:
        """Riser that ends exactly at `t` (a reveal or drop)."""
        return self.add(t, "riser", gain=gain, align="end", length=length)

    @staticmethod
    def pan_from_x(x: float, width: float = 1080, spread: float = 0.6) -> float:
        return max(-1.0, min(1.0, (x / width * 2 - 1) * spread))

    # -- rendering --------------------------------------------------------------
    def _voice(self, n: int) -> tuple[list[float], list[float], list[float]]:
        """Narration (stereo) + its speech envelope used for ducking."""
        L, R, env = [0.0] * n, [0.0] * n, [0.0] * n
        if self.narration is None:
            return L, R, env
        raw = subprocess.run([_ffmpeg(), "-v", "error", "-i", str(self.narration), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        import array

        a = array.array("f")
        a.frombytes(raw)
        g = self.narration_gain
        m = min(n, len(a))
        for i in range(m):
            L[i] = R[i] = a[i] * g
        # envelope follower (10 ms attack, 250 ms release) -> 0..1 "voice active"
        att, rel = math.exp(-1 / (0.01 * SR)), math.exp(-1 / (0.25 * SR))
        e = 0.0
        for i in range(m):
            x = abs(a[i])
            c = att if x > e else rel
            e = c * e + (1 - c) * x
            env[i] = min(1.0, e / 0.05)
        return L, R, env

    def _ambience(self, n: int) -> tuple[list[float], list[float]]:
        amb = self.ambience
        L, R = [0.0] * n, [0.0] * n
        if amb is None or n == 0:
            return L, R
        rng = sfx.mulberry32(amb.seed)
        voices = [(amb.root_hz * m, d) for m, d in ((1, -6), (1, 7), (1.5, -3), (2, 4), (3, 9))]
        phases = [[rng(), rng()] for _ in voices]
        inv = 1 / SR
        lp_l = lp_r = 0.0
        air = sfx.noise("pink", n, amb.seed + 11)
        fade = int(1.5 * SR)
        for i in range(n):
            t = i * inv
            bright = amb.brightness * (0.75 + 0.25 * math.sin(TWO_PI * t / 9.0))
            k = 0.002 + 0.04 * bright
            sl = sr = 0.0
            for j, (f, cents) in enumerate(voices):
                w = 1 / (j + 1)
                fl = f * 2 ** (cents / 1200)
                fr = f * 2 ** (-cents / 1200)
                pl, pr = phases[j]
                sl += (2 * pl - 1) * w
                sr += (2 * pr - 1) * w
                phases[j][0] = (pl + fl * inv) % 1
                phases[j][1] = (pr + fr * inv) % 1
            lp_l += k * (sl - lp_l)
            lp_r += k * (sr - lp_r)
            breath = 0.8 + 0.2 * math.sin(TWO_PI * t / 6.5)
            g = amb.level * breath * min(1.0, i / fade, (n - i) / fade)
            L[i] = (lp_l * 0.5 + air[i] * 0.05 * bright) * g
            R[i] = (lp_r * 0.5 + air[(i + 4801) % n] * 0.05 * bright) * g
        return L, R

    @staticmethod
    def _anchor(L: list[float], R: list[float], align: str) -> int:
        if align == "end":
            last = max((i for i in range(len(L)) if abs(L[i]) + abs(R[i]) > 1e-3), default=len(L) - 1)
            return last
        if align == "peak":
            win = int(0.02 * SR)
            best, arg, acc = -1.0, 0, 0.0
            env = [abs(a) + abs(b) for a, b in zip(L, R, strict=True)]
            for i, v in enumerate(env):
                acc += v
                if i >= win:
                    acc -= env[i - win]
                if acc > best:
                    best, arg = acc, i - win // 2
            return max(0, arg)
        return 0

    def render(self) -> tuple[list[float], list[float]]:
        n = math.ceil(self.duration * SR)
        vl, vr, venv = self._voice(n)
        al, ar = self._ambience(n)
        duck_lin = 10 ** (self.duck_db / 20)
        L = [vl[i] + al[i] * (1 - (1 - duck_lin) * venv[i]) for i in range(n)]
        R = [vr[i] + ar[i] * (1 - (1 - duck_lin) * venv[i]) for i in range(n)]
        cache: dict[str, tuple[list[float], list[float]]] = {}
        for c in sorted(self.cues, key=lambda c: c.t):
            key = repr((c.sound if isinstance(c.sound, str) else id(c.sound), sorted(c.tweaks.items())))
            if key not in cache:
                doc = sfx.preset(c.sound, **c.tweaks) if isinstance(c.sound, str) else c.sound
                cache[key] = sfx.render(doc, SR)
            sl, sr = cache[key]
            start = round(c.t * SR) - self._anchor(sl, sr, c.align)
            ang = (c.pan + 1) * math.pi / 4
            gl, gr = math.cos(ang) * math.sqrt(2) * c.gain, math.sin(ang) * math.sqrt(2) * c.gain
            for i in range(len(sl)):
                j = start + i
                if 0 <= j < n:
                    d = 1 - (1 - duck_lin) * venv[j] if c.duck else 1.0
                    L[j] += sl[i] * gl * d
                    R[j] += sr[i] * gr * d
        sfx._limit(L, R, 0.97)
        return L, R

    def export(self, path: str | Path, *, loudness: float | None = -14.0) -> Path:
        """Write the mix. `.wav` is written directly; other formats (and loudness) go through ffmpeg."""
        L, R = self.render()
        path = Path(path)
        wav = path if path.suffix.lower() == ".wav" and loudness is None else path.with_suffix(".mix.wav")
        sfx.write_wav(wav, L, R, SR)
        if wav == path:
            return path
        cmd = [_ffmpeg(), "-v", "error", "-y", "-i", str(wav)]
        if loudness is not None:
            cmd += ["-af", f"loudnorm=I={loudness}:TP=-1.0:LRA=11", "-ar", str(SR)]
        ext = path.suffix.lower()
        cmd += {"m4a": ["-c:a", "aac", "-b:a", "192k"], "mp3": ["-c:a", "libmp3lame", "-q:a", "2"]}.get(ext[1:], []) + [str(path)]
        subprocess.run(cmd, check=True)
        wav.unlink(missing_ok=True)
        return path


TWO_PI = 2 * math.pi
