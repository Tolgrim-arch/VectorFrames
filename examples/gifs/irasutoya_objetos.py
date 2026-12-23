"""Vector-irasutoya: hands that hold things, strong faces, and hair made of a fringe and a back.
    python -m vectorframes gif examples/gifs/irasutoya_objetos.py"""

from pathlib import Path as File

from vectorframes import Group, keys
from vectorframes.project import project_look
from vectorframes.svgfile import illustration

look = project_look(File(__file__).parents[2] / "styles" / "vector-irasutoya")
EACH, W, H = 1.6, 1080, 1080
SECONDS = EACH * 5
leo = look.person("leo", 290, 1110, 1.38, hair="messy", hair_color="#3b2620", skin="#ffd2ab", top="hoodie", top_color="#45b5cb")
ana = look.person("ana", 740, 1110, 1.38, hair="braids", fringe="wispy", hair_color="#8a4a2c", skin="#ffd2ab", top="sweater", top_color="#f0b95a", bottom="skirt")
at = lambda n: n * EACH
leo.feel("happy").hold(look.mic("mic"), "wrap", at=0, until=at(1), by=(0.5, 0.62), to=(40, -196)).talk(0.2, at(1) - 0.2)
ana.feel("dazzled").hold(look.flag("flag"), "grip", at=0, until=at(1), by=(0.03, 0.88))
leo.feel("hungry", at=at(1)).pose("clasp", at=at(1))
ana.feel("greedy", at=at(1)).hold(look.cup("cup", 62, "#e8606a"), "wrap", at=at(1), until=at(2))
leo.feel("flushed", at=at(2)).pose("scratch_head", at=at(2))
ana.feel("blushing", at=at(2)).hold(look.book("book", 150, open=True), "thumbs", at=at(2), until=at(3), hand="both")
leo.feel("panicked", at=at(3)).pose("cheeks", at=at(3))
ana.feel("enraged", at=at(3)).pose("guts", at=at(3))
leo.feel("vacant", at=at(4)).pose("rest", at=at(4))
ana.feel("sinister", at=at(4)).pose("crossed", at=at(4))
pages = [Group(f"p{n}", opacity=keys((0, 1 if n == 0 else 0), (at(n) or 0.01, 1, "hold")), children=[look.page(f"page{n}", c)]) for n, c in enumerate(("#e6f3fb", "#fdf3dd", "#fdeef0", "#eef0f6", "#ece8f6"))]
composition = illustration(*pages, leo.element(SECONDS), ana.element(SECONDS), width=W, height=H, background="#e6f3fb", duration=SECONDS)
