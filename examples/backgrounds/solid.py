"""Technique B of the study: writes a self-contained page that paints the same place in real 3D (webgl.js).

    python examples/backgrounds/solid.py build/solid.html          # open it in a browser; draw(yaw, dx) in the console moves the camera
"""

import base64
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import sunlight
from shop import H, W, build, girl, sky, stand

from vectorframes.elements import Group
from vectorframes.svgfile import illustration, svg_text

MORE = 320                                                                     # px of sky at each side, for a camera that turns


def page() -> str:
    p = build()
    x, y, size = stand(p)
    sp, (w, h) = p.space, p.sheets[-1].size
    sheets = [{"body": s.body, "marks": s.marks, "casts": s.casts, "takes": s.takes, "seen": getattr(s, "seen", True), "figure": s.figure is not None} for s in p.sheets]
    scene = {"sun": p.sun, "eye": p.eye, "yaw": math.atan2(sp.s, sp.c), "cam": [sp.f / (W / 2), 1 - 2 * sp.horizon / H], "blue": sunlight.BLUE, "ember": sunlight.EMBER, "peach": sunlight.PEACH, "veil": sunlight.VEIL, "sheets": sheets}
    cut, front = girl("t"), girl()
    cut.x, cut.y, cut.size, front.x, front.y, front.size = w / 2, h, 1, x, y, size
    svg = lambda *els, w=W, h=H, clear=True: svg_text(illustration(*els, width=round(w), height=round(h)), 0.0, transparent=clear)
    url = lambda s: "data:image/svg+xml;base64," + base64.b64encode(s.encode()).decode()
    js = (Path(__file__).parent / "webgl.js").read_text(encoding="utf-8")
    return f"""<!doctype html><meta charset="utf-8"><body style="margin:0"><canvas width="{W}" height="{H}" style="position:absolute;left:0;top:0"></canvas>
<div style="position:absolute;left:0;top:0">{svg(front.element(1))}</div><script>{js}</script><script>
const picture = async (u, w, h) => {{ const i = new Image(); i.src = u; await i.decode(); const c = new OffscreenCanvas(w, h); c.getContext("2d").drawImage(i, 0, 0, w, h); return c; }};
(async () => {{ load({json.dumps(scene)}, await picture("{url(svg(cut.element(1), w=w, h=h))}", 924, 1320), await picture("{url(svg(Group("sky_all", x=MORE, children=sky(MORE)), w=W + 2 * MORE, clear=False))}", {W + 2 * MORE}, {H})); draw(); document.title = "ready"; }})();
</script></body>"""


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "build/solid.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(), encoding="utf-8")
    print(out)
