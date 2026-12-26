

# ----------------------------------------------------------------------------- repository short: who lives this story, and the pieces of a program
from vectorframes.irasuto_care import card  # noqa: F401
from vectorframes.repo_pieces import belt, chip, count_up, editor, repo_card  # noqa: F401
from vectorframes.technical import terminal  # noqa: F401

CAST = {
    "maker": {"figure": "feminine", "face": "oval", "eyes": "round", "brows": "short", "nose": "dot", "skin": "#fcc99c", "hair_color": "#3a2a30", "hair": "bob", "woman": True, "top": "hoodie", "top_color": "#e8808a", "accent": "#ffffff", "bottom": "trousers", "bottom_color": "#5a7f9c", "extras": ("glasses",)},
}


def who(name, id, x=0, y=FLOOR, size=1.4, **kw):  # noqa: F821
    """Somebody of this story, always the same, whatever the id: say here their head and body (skill vf-characters)."""
    return person(id, x, y, size, **{"vary": False, **CAST[name], **kw})  # noqa: F821
