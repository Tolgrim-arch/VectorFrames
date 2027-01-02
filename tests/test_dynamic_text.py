"""dynamic_text: the words of a voice become the layout of a Short, with nothing written by hand."""

import re

import pytest

from vectorframes import Composition, Rect, Scene, Storyboard, catalog
from vectorframes.align import estimate_words
from vectorframes.captions import caption_elements
from vectorframes.dynamic_text import DARK, LIGHT, dynamic, dynamic_text, phrases
from vectorframes.kinetic import hits
from vectorframes.layout import text_boxes
from vectorframes.platforms import SAFE, hidden
from vectorframes.project import new_project
from vectorframes.reportage import spoken

SAID = "Steam se queda con el 30% de cada juego que compras. De 20 dólares, seis nunca llegan a quien lo hizo. ¿Por qué? Porque ahí están 14,8 millones de jugadores."
WORDS = estimate_words(SAID)
END = WORDS[-1].end + 1


def film(**kw):
    cut = next(w.start for w in WORDS if w.text == "Por")
    return dynamic_text(Composition(scenes=[Scene("a", cut, "#f4efe4", [Rect("r", w=9, h=9)]), Scene("b", END - cut, "#0c0820", [Rect("r", w=9, h=9)])]), WORDS, **kw)


def test_every_word_is_written_once_in_order_and_on_its_second():
    els = dynamic(WORDS)
    got = [(c.children[-1].text.strip("¿?"), c.children[-1].opacity) for g in els for c in g.children]
    assert [s for s, _ in got] == [w.text for w in WORDS]
    for w, (_, seen) in zip(WORDS, got, strict=True):
        assert seen.value(w.start + 0.2) == 1
    assert "¿Por" in str(els) and "qué?" in str(els)


def test_phrases_are_short_and_do_not_end_on_a_word_that_leans_on_the_next():
    got = [[WORDS[i].text for i in p] for p in phrases(WORDS)]
    assert [s for p in got for s in p] == [w.text for w in WORDS] and max(map(len, got)) <= 7
    assert not any(p[-1] in ("de", "el", "que", "a", "lo") for p in got)
    cut = WORDS[4].start
    assert any(p[0] == 4 for p in phrases(WORDS, [cut]))                       # a phrase does not cross a cut


def test_it_stays_in_what_the_apps_leave_free_and_phrases_do_not_overlap():
    comp, t = film(), 0.3
    while t < END:
        boxes = [b for b in text_boxes(comp.overlays, t) if not b.id.endswith(("s", "b"))]
        assert len({b.owner for b in boxes}) <= 1
        t += 0.25
    for w in WORDS:
        for b in text_boxes(comp.overlays, w.start + 0.7):
            assert not hidden((b.x0, b.y0, b.x1, b.y1), 1080, 1920), (b, SAFE)


def test_the_ink_is_read_over_each_scene_and_a_scene_may_keep_quiet():
    fills = lambda comp: {c.children[-1].fill for g in comp.overlays for c in g.children}
    assert {LIGHT, DARK} <= fills(film())
    assert DARK not in fills(film(at={"a": None}))
    assert {h.kind for h in hits(film())} <= {"tick", "thump"}
    with pytest.raises(ValueError, match="no scene"):
        film(at={"zz": None})


def test_figures_are_large_and_keep_their_sign():
    size = {c.children[-1].text: c.children[-1].size for g in dynamic(WORDS) for c in g.children}
    assert size["30%"] > 1.9 * size["Steam"] and size["14,8"] > 1.9 * size["jugadores"]


def test_a_new_project_has_it_without_asking(tmp_path):
    p = new_project(tmp_path, "a", request="un short sobre Steam")
    assert re.search(r'^CAPTIONS = "dynamic"', (p / "look.py").read_text(), re.MULTILINE)
    assert "Texto Dinámico" in catalog.named_in("hazlo con Texto Dinámico")
    assert caption_elements(WORDS, "dynamic")[0].id == "cap0"
    with pytest.raises(ValueError, match="dynamic"):
        caption_elements(WORDS, "nope")


def test_under_the_text_that_a_scene_writes_at_the_top(tmp_path):
    (tmp_path / "s.md").write_text('# x\n\n## Scenes\n\n### Scene 1 - a · "Steam"\n- Picture: una caja\n- Happens: late\n- Says: algo\n- Text: "STEAM" on "queda" (top)\n\n### Scene 2 - b · "Por"\n- Picture: una caja\n- Happens: late\n- Says: algo\n- Carries: la caja\n')
    board = Storyboard.load(tmp_path / "s.md", WORDS)
    for n in "ab":
        board.scene(n)(lambda s: [Rect("r", w=9, h=9)])
    ys = [g.y for g in board.build(captions="dynamic").overlays]
    assert ys[0] > ys[-1]


def test_without_a_voice_it_writes_itself():
    g = spoken("t", "se *acabó* el juego", since=0.4)
    assert [round(h.at, 2) for h in g.sounds] == sorted(round(h.at, 2) for h in g.sounds) and g.sounds[0].at == pytest.approx(0.36)
