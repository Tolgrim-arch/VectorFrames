import pytest

from vectorframes import Actor, Storyboard
from vectorframes.actor import ACTIONS, EXPRESSIONS
from vectorframes.align import estimate_words
from vectorframes.animation import Layered, keys
from vectorframes.cli import main
from vectorframes.composition import compile_hyperframes
from vectorframes.project import new_project
from vectorframes.story import check_script, check_storyboard, ledger
from vectorframes.storyboard import StoryboardError, parse

SCRIPT = """# Script
- Story engine: {engine}
- Who: a baker
- Wants: bread that rises
- Obstacle: the oven lies about its temperature
- Viewer's question: why does the bread fail?
- Last line: It was never the bread.
- Send-to-a-friend moment: the thermometer

## Hook (0–3 s)
- (problem) This bread is flat again.
- (curiosity) One dial ruins every loaf.
- (contrarian) Your recipe is fine.

## Narration
{text}
"""
GOOD = "This bread is flat again. But the recipe is perfect. So the baker changes the flour. Still flat. But then a thermometer goes in. It was never the bread."
BOARD = """## Scenes
### Scene 1 — hook · "This bread"
- Energy: 3
- Change: hopeful → flat
- Question: why does the bread fail?
- Shot: close
- Camera: push-in; shake on "flat"
- Acting: happy; sad on "flat"
- Text: "DAY 12" on "bread"
- Transition out: whip-left
- Sound: thud on "flat" (peak)
### Scene 2 — flour · "So the baker"
- Joint: SO
- Energy: 1
- Change: sure → lost
- Question: why does the bread fail?
- Shot: medium
- Camera: drift-left
- Acting: determined; droop on "still"
- Transition out: cut
### Scene 3 — truth · "But then"
- Joint: BUT
- Energy: 5
- Change: blind → sees it
- Shot: wide
- Camera: pull-out
- Acting: shocked on "thermometer"; oven: sad on "never"
- Hold: 2
"""


def codes(findings, level=None):
    return {f.code for f in findings if level in (None, f.level)}


def script(text=GOOD, engine="mystery"):
    return SCRIPT.format(text=text, engine=engine)


def board(md=BOARD):
    return Storyboard(parse(md), estimate_words(GOOD))


def test_good_script_is_clean():
    assert check_script(script()) == []


@pytest.mark.parametrize("text,code", [
    ("Hola a todos, hoy les traigo algo.", "hook-slow"),
    ("Este gato vuela. Y luego aterriza.", "and-then"),
    ("Tiene luces, cámaras, motores, alas y sirenas.", "list"),
    ("Mira esto. Comenta 'GUIA' y te la paso.", "engagement-bait"),
    ("Look at this. Comment YES below.", "engagement-bait"),
    ("Look at this. Tag a friend.", "engagement-bait"),
    ("El motor gira. " * 20, "no-turn"),
    ("El motor gira pero falla. " * 40, "length"),
])
def test_script_problems_in_any_topic(text, code):
    assert code in codes(check_script(script(text)))


def test_honest_question_is_not_bait():
    assert "engagement-bait" not in codes(check_script(script("Este gato vuela. ¿Tú lo dejarías salir? Comenta qué harías.")))


def test_blank_story_decisions_block():
    assert {"plan", "hooks"} <= codes(check_script("## Narration\nHola mundo."), "error")
    assert "engine" in codes(check_script(script(engine="features")), "error")


def test_storyboard_follows_words_and_carries_mood():
    b = board()
    assert [x.id for x in b.beats] == ["hook", "flour", "truth"]
    assert b.beats[0].end == b.beats[1].start == pytest.approx(b.words[10].start - 0.08, abs=1e-3)
    assert b.words[10].text == "So"
    assert b.duration == pytest.approx(b.words[-1].end + 2, abs=1e-3)
    b._acting_for(b.beats[0], "lead")
    assert b._mood_before(b.beats[1], "lead") == "sad"
    assert b._mood_before(b.beats[2], "oven") is None
    assert codes(check_storyboard(b), "error") == set()
    assert len(ledger(b)) == 1


def test_storyboard_reports_every_mistake_at_once():
    bad = BOARD.replace("Shot: wide", "Shot: huge").replace("Camera: drift-left", "Camera: fly").replace('"But then"', '"banana"')
    with pytest.raises(StoryboardError) as e:
        board(bad)
    assert all(x in str(e.value) for x in ("huge", "fly", "banana"))


def test_flat_storyboard_is_flagged():
    md = BOARD.replace("hopeful → flat", "flat → flat").replace("- Joint: BUT\n", "").replace("- Question: why does the bread fail?\n- Shot: medium", "- Shot: medium")
    assert {"no-change", "no-joint", "no-question"} <= codes(check_storyboard(board(md)), "error")


def test_build_compiles_with_placeholders_and_drawn_scenes(tmp_path):
    b = board()

    @b.scene("hook")
    def hook(s):
        return s.perform(Actor("loaf")).element(s.duration)

    comp = b.build()
    assert comp.duration == pytest.approx(b.duration, abs=0.01)
    html = compile_hyperframes(comp, tmp_path).read_text(encoding="utf-8")
    assert "s0_loaf" in html and "s1_vf_note" in html and "s0_vf_note" not in html
    sounds = [(c.sound, c.align) for c in b.sound_design().cues]
    assert ("whoosh", "peak") in sounds and ("thud", "peak") in sounds


def test_every_expression_and_action_renders_and_returns_to_rest():
    a = Actor("a")
    for i, e in enumerate(EXPRESSIONS):
        a.express(e, i)
    for i, n in enumerate(ACTIONS):
        a.act(n, i * 2 + 1)
    g = a.element(30)
    for t in (0, 1.05, 5.5, 29):
        assert "nan" not in g.to_svg(t)
    jump = Actor("b").act("jump", 1).element(4).children[-1]
    assert jump.prop("y", 1.18) < -200 and jump.prop("y", 3) == pytest.approx(0)


def test_layered_adds_offsets():
    a = Layered(10, keys((0, 0), (1, 5, "linear")), keys((0, 1), (1, 2, "linear")))
    assert a.value(1) == pytest.approx(17)


def test_projects_are_compared_and_render_is_blocked(tmp_path, capsys):
    old = new_project(tmp_path, "old")
    (old / "script.md").write_text(script(), encoding="utf-8")
    new = new_project(tmp_path, "new")
    assert main(["render", str(new / "video.py"), "-o", str(tmp_path / "out")]) == 1
    (new / "script.md").write_text(script(), encoding="utf-8")
    capsys.readouterr()
    assert main(["check", str(new)]) == 0
    assert "repeat-engine" in capsys.readouterr().out
