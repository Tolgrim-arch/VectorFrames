"""Pieces of the style dithering: materials, skies and signs for `vectorframes.pulse`. Change them for this video: a palette that means something here is
better than this one. What each piece is for: styles/dithering/STYLE.md."""

from vectorframes.pulse import Paint, Theme

LINE = "#150d2c"                                          # outline of everything: a very dark tone of the background, never pure black
SKY = ("#0b0a22", "#110f30", "#191540", "#231b52")        # dark at the thing, lighter away from it: c.sky(SKY, centre=(180, 330), radius=430)
SKIES = {
    "night": SKY,
    "deep": ("#0b1230", "#101c42", "#162a58", "#1c3a6c"),
    "ember": ("#241026", "#38142f", "#571d36", "#7a2c3a"),
    "paper": ("#fbf0d6", "#f3e0ba", "#e7cc9c", "#d8b680"),
    "mint": ("#e6f6e4", "#c4e8cf", "#9bd4bd", "#6fb8a8"),
    "blood": ("#3a0d1f", "#5c1428", "#861f33", "#b03543"),
}

# Ramps from shadow to light. Shadows turn to violet or blue and lights to yellow: a ramp of one hue looks like plastic.
MATERIALS = {
    "steel": Paint(("#2a2850", "#565a8c", "#8f97c4", "#c9d0ee", "#ffffff"), shine=1),
    "gold": Paint(("#6e3410", "#b06a18", "#e29a2a", "#ffc94a", "#fff0a8"), shine=0.45),
    "copper": Paint(("#6b2413", "#a8441c", "#dc6f2e", "#ff9c55", "#ffd3a0"), shine=0.4),
    "red": Paint(("#6b1030", "#b1233f", "#e8433f", "#ff7a62", "#ffc0a8")),
    "blue": Paint(("#1a2a6e", "#2450a8", "#2b7fc4", "#58b2ec", "#b8e6ff")),
    "teal": Paint(("#10203c", "#17395a", "#1f5a78", "#2f8296", "#6cc3c0"), shine=0.15),
    "green": Paint(("#123c34", "#1f6a48", "#3a9a50", "#7cc95a", "#d2f08a")),
    "violet": Paint(("#2a1552", "#4c2a86", "#7a48b8", "#ad7be0", "#e0c0ff")),
    "bone": Paint(("#7a5a62", "#b08f86", "#dcc3a8", "#f5e6cb", "#fffaf0")),
    "flesh": Paint(("#7a2440", "#b8415a", "#e2707a", "#f7a59c", "#ffd8c8"), shine=0.25),
    "rubber": Paint(("#17132e", "#28224a", "#3d3668", "#5a5290")),
    "glass": Paint(("#5a86b8", "#a6d4f0", "#e8faff"), ghost=0.93),
}

THEME = Theme(paper="#fdf1dc", ink="#1b1238", accent="#e8433f", second="#2b7fc4", frame="#c98a2d", frame_light="#ffd166", dark="#150d2c", light="#fdf1dc",
              lcd="#8ff0c0", lcd_ink="#0f4a3a", stripes=("#2fb7a8", "#fdf1dc"))

STYLEFRAMES = {}      # each video draws its own
