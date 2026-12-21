"""Offline aligner accuracy on synthetic speech with known word boundaries (needs espeak-ng).

Two ground truths:
  concat     - every word synthesized alone and concatenated (exact boundaries, unnaturally clean)
  continuous - the whole text synthesized at once; boundary k = length of the synthesized prefix k
               (natural coarticulation; prefix-final lengthening adds some noise to the truth itself)

Usage: python benchmarks/alignment/synthetic.py <text-file> [--rate 175]
"""

from __future__ import annotations

import argparse
import array
import re
import subprocess
import tempfile
import wave
from pathlib import Path

from vectorframes.align import align_script
from vectorframes.text import tokenize_script


def synth(text: str, out: Path, rate: int) -> tuple[array.array, int]:
    subprocess.run(["espeak-ng", "-v", "es-419", "-s", str(rate), text, "-w", str(out)], check=True)
    with wave.open(str(out)) as f:
        a = array.array("h")
        a.frombytes(f.readframes(f.getnframes()))
        return a, f.getframerate()


def stats(errs: list[float]) -> str:
    e = sorted(errs)
    n = len(e)
    return (f"words={n} median={e[n // 2] * 1000:.0f} ms p90={e[int(n * 0.9)] * 1000:.0f} ms "
            f"max={e[-1] * 1000:.0f} ms within100ms={sum(x <= 0.1 for x in e) / n:.0%}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("text")
    ap.add_argument("--rate", type=int, default=175)
    a = ap.parse_args()
    script = Path(a.text).read_text(encoding="utf-8")
    plain = re.sub(r"\[[^\]]*\]", "", script)
    words = tokenize_script(script)
    tmp = Path(tempfile.mkdtemp())

    # concat
    out, truth, sr = array.array("h"), [], 22050
    for w in words:
        s, sr = synth(w.text, tmp / "w.wav", a.rate)
        idx = [i for i, v in enumerate(s) if abs(v) > 600]
        truth.append(len(out) / sr)
        out.extend(s[idx[0]: idx[-1] + 1])
        out.extend([0] * int({0: 0.015, 0.5: 0.18, 1.0: 0.35, 1.5: 0.6}[w.pause_after] * sr))
    with wave.open(str(tmp / "concat.wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sr)
        f.writeframes(out.tobytes())
    got = align_script(tmp / "concat.wav", script)
    print("concat    ", stats([abs(g.start - t) for g, t in zip(got, truth, strict=True)]))

    # continuous
    full, sr = synth(plain, tmp / "cont.wav", a.rate)
    lead = next(i for i, v in enumerate(full) if abs(v) > 500) / sr
    ends, pos = [], 0
    for w in words:
        m = re.compile(re.escape(w.text)).search(plain, pos)
        pos = m.end()
        s, _ = synth(plain[:pos], tmp / "p.wav", a.rate)
        ends.append(max(i for i, v in enumerate(s) if abs(v) > 500) / sr)

    def onset(t: float) -> float:
        i, win = int(t * sr), int(0.01 * sr)
        while i + win < len(full) and max(abs(x) for x in full[i:i + win]) < 800:
            i += win
        return i / sr

    truth = [lead] + [onset(e) for e in ends[:-1]]
    got = align_script(tmp / "cont.wav", script)
    print("continuous", stats([abs(g.start - t) for g, t in zip(got, truth, strict=True)]))


if __name__ == "__main__":
    main()
