# AGENTS.md
VectorFrames compiles Python-authored vector motion graphics to HyperFrames projects.
- Keep the core stdlib-only and deterministic. All animation is evaluated in Python and baked per frame; the JS runtime only applies values.
- The HTML contract (tested):
  - a `window.__timelines[id]` adapter;
  - no `data-layer`;
  - no template-literal selectors;
  - no CSS `transform-origin`;
  - no external scripts.
- Element ids must be unique per scene (the compiler prefixes them per scene with `s{i}_`).
- Before delivering a video:
  1. run `pytest` and `ruff check .`;
  2. run `python -m vectorframes preview` and look at the PNG;
  3. run `lint` and `render`, then compare frames against the preview.
- Never report quality scores; report measured facts (lint result, duration, parity MAE).
