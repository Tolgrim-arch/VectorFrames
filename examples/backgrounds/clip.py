"""The place in real 3D inside a HyperFrames video of 3 s: the camera walks along the shop and turns, the character stays on her feet.

    python examples/backgrounds/clip.py build/clip          # then, in that folder: npx -y hyperframes@0.10.58 render -o video.mp4
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from solid import page

from vectorframes import Composition, Rect, Scene
from vectorframes.composition import compile_hyperframes

MOVE = """(() => { const FOOT = [-1.75, 0, 4.95], ease = u => u * u * (3 - 2 * u), tl = window.__timelines.main, old = tl.seek;
window.paint = t => { window.now = t; if (!window.placeReady) return; const u = ease(Math.min(1, Math.max(0, t / 3))), dx = -.55 + 1.25 * u, yaw = -.07 + .17 * u; draw(yaw, dx);
  const a = at(FOOT), b = at(FOOT, yaw, dx), k = b[2] / a[2]; document.getElementById("mia").style.transform = `translate(${b[0] - a[0] * k}px,${b[1] - a[1] * k}px) scale(${k})`; };
tl.seek = t => { old(t); paint(+t || 0); return tl; }; })();"""


def build(folder: Path) -> Path:
    index = Path(compile_hyperframes(Composition(1080, 1920, 30, [Scene("s", 3, background="#7fb9d8", elements=[Rect("r", x=5, y=5, w=4, h=4, fill="#7fb9d8")])]), folder))
    body = page().split('<body style="margin:0">')[1].removesuffix("</body>").replace('<div style="', '<div id="mia" style="transform-origin:0 0;', 1).replace("draw(); document", "window.placeReady = true; paint(window.now || 0); document")
    drawing, painter, start = body.split("<script>")
    html = index.read_text(encoding="utf-8").replace("  </div>\n  <script>window.__VF", f'<div style="position:absolute;inset:0">{drawing}</div>\n  </div>\n  <script>window.__VF', 1)
    index.write_text(html.replace("</body>", f"<script>{painter}<script>{MOVE}</script><script>{start}</body>"), encoding="utf-8")
    return index


if __name__ == "__main__":
    print(build(Path(sys.argv[1] if len(sys.argv) > 1 else "build/clip")))
