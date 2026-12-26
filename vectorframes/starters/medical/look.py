

# ----------------------------------------------------------------------------- medical short: the people of this story, and what surrounds them
from vectorframes.irasuto_care import card, drip, plaster, splash  # noqa: F401

CAST = {
    "victim": {"figure": "slim", "face": "classic", "eyes": "tall", "brows": "short", "nose": "dot", "skin": "#fcc99c", "hair_color": "#5a3a24", "hair": "short", "top": "tee", "top_color": "#4f9bd0", "bottom": "shorts", "bottom_color": "#e0b04a", "shoe_color": "#c8463c"},
    "doctor": {"figure": "feminine", "face": "oval", "eyes": "droopy", "brows": "arched", "nose": "button", "skin": "#dc9a5f", "hair_color": "#231a1d", "hair": "bun", "woman": True, "top": "coat", "top_color": "#ffffff", "shirt_color": "#8fd0c4", "bottom": "trousers", "bottom_color": "#5a7f9c", "extras": ("glasses",)},
}


def who(name, id, x=0, y=FLOOR, size=1.4, **kw):  # noqa: F821
    """Somebody of this story, always the same, whatever the id: say here their head and body (skill vf-characters)."""
    return person(id, x, y, size, **{"vary": False, **CAST[name], **kw})  # noqa: F821
