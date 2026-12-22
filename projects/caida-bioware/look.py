"""Look of caida-bioware: art.md as code. The styleframes and every scene use these pieces, so nothing is designed twice."""

PALETTE = {}          # "name": "#rrggbb", the ones in art.md
CAPTIONS = "clean"     # a preset of vectorframes.captions, or None for a video without captions
CAPTION_OPTIONS = {}  # y, size, family, weight, color, active, plate...
TEXT_STYLE = {}       # on-screen text from the storyboard: size, weight, family, color, y, x, align, plate, enter

# Reusable pieces: functions that return elements, e.g. def horizon(id, y): ...

STYLEFRAMES = {}      # "name": function returning a list of elements (the first one covers the background)
