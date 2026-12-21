"""Offline aligner vs Whisper (faster-whisper small) on a real recording.

Usage: python benchmarks/alignment/vs_whisper.py <audio> <script.txt>
Whisper word starts are used as the reference (they are themselves approximate, ~±50-100 ms).
"""

import sys
from pathlib import Path

from vectorframes.align import align_script, transcribe

audio, script = sys.argv[1], Path(sys.argv[2]).read_text(encoding="utf-8")
ref, method = transcribe(audio, script, backend="faster-whisper")
mine = align_script(audio, script)
e = sorted(abs(a.start - b.start) for a, b in zip(mine, ref, strict=True) if b.source == "asr")
n = len(e)
print(f"reference={method} matched={n}/{len(ref)} median={e[n // 2] * 1000:.0f} ms p90={e[int(n * 0.9)] * 1000:.0f} ms "
      f"within100ms={sum(x <= 0.1 for x in e) / n:.0%} within200ms={sum(x <= 0.2 for x in e) / n:.0%}")
