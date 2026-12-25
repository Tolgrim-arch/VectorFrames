

# ----------------------------------------------------------------------------- medical short: the people of this story, and what surrounds them
from vectorframes.irasuto_care import card, drip, plaster, splash  # noqa: F401

CAST = {
    "victim": {"skin": "#fcc99c", "hair_color": "#5a3a24", "hair": "short", "top": "tee", "top_color": "#4f9bd0", "bottom": "shorts", "bottom_color": "#e0b04a", "shoe_color": "#c8463c"},
    "doctor": {"skin": "#dc9a5f", "hair_color": "#231a1d", "hair": "bun", "woman": True, "top": "coat", "top_color": "#ffffff", "shirt_color": "#8fd0c4", "bottom": "trousers", "bottom_color": "#5a7f9c", "extras": ("glasses",)},
}


def who(name, id, x=0, y=FLOOR, size=1.4, **kw):  # noqa: F821
    """Somebody of this story, always the same."""
    return person(id, x, y, size, **{**CAST[name], **kw})  # noqa: F821
