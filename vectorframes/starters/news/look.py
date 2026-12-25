

# ----------------------------------------------------------------------------- news short: who lives this story, and the pieces of a piece of news
from vectorframes.irasuto_care import card  # noqa: F401
from vectorframes.news_pieces import balance, calendar, front_page, goal, stamp, verdict  # noqa: F401

CAST = {
    "player": {"skin": "#fcc99c", "hair_color": "#5a3a24", "hair": "short", "top": "hoodie", "top_color": "#4f9bd0", "accent": "#ffffff", "bottom": "trousers", "bottom_color": "#5a6b86"},
    "anchor": {"skin": "#dc9a5f", "hair_color": "#231a1d", "hair": "bob", "woman": True, "top": "suit", "top_color": "#3f5f8f", "shirt_color": "#ffffff", "bottom": "trousers", "bottom_color": "#3f5f8f"},
    # whoever speaks for a company is nobody in particular: no face, name or logo of a real person
    "company": {"skin": "#f3c9a0", "hair_color": "#6b6470", "hair": "short", "top": "suit", "top_color": "#5b5866", "shirt_color": "#ffffff", "extras": ("tie",), "bottom": "trousers", "bottom_color": "#5b5866"},
}


def who(name, id, x=0, y=FLOOR, size=1.4, **kw):  # noqa: F821
    """Somebody of this story, always the same."""
    return person(id, x, y, size, **{**CAST[name], **kw})  # noqa: F821
