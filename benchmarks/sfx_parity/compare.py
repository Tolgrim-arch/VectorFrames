"""Compare the Python SFX engine with reference renders of the original TypeScript engine.

Usage: python benchmarks/sfx_parity/compare.py <reference_all.json>   (from export_reference.ts)
       python benchmarks/sfx_parity/compare.py tests/sfx_reference.json   (3 presets kept in the repo)
"""

import json
import sys
import time
from pathlib import Path

from vectorframes import sfx

ref = json.loads(Path(sys.argv[1]).read_text())
worst, t0 = 0.0, time.time()
for name, (rl, rr) in ref.items():
    L, R = sfx.render(sfx.preset(name))
    assert len(rl) == len(L[::97]), name
    e = max(max(abs(a - b) for a, b in zip(rl, L[::97])), max(abs(a - b) for a, b in zip(rr, R[::97])))
    worst = max(worst, e)
    print(f"{name:16s} max abs error {e:.1e}")
print(f"presets={len(ref)} worst={worst:.1e} time={time.time() - t0:.1f}s")
