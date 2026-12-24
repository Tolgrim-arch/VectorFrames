"""The recommended technique: a place in metres, one sun, everything painted as flat vector shapes.

    python -m vectorframes draw examples/backgrounds/study.py --still
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from shop import H, W, build, girl, painted, sky, stand, wires

from vectorframes.svgfile import illustration

place = build()
mia = girl()
mia.x, mia.y, mia.size = stand(place)
composition = illustration(painted(*sky(), *place.elements(), wires(place)), mia.element(1), width=W, height=H)
