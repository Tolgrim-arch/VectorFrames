"""Structural checks and the executable storyboard. The fixtures are the evaluation cases, good and bad."""

import re
import shutil
from pathlib import Path

import pytest

from vectorframes import Actor, Storyboard
from vectorframes.actor import ACTIONS, EXPRESSIONS
from vectorframes.align import estimate_words
from vectorframes.animation import Layered, keys
from vectorframes.cli import main
from vectorframes.composition import compile_hyperframes
from vectorframes.project import narration_text, new_project
from vectorframes.story import check_art, check_research, check_script, check_stage, check_story, check_storyboard
from vectorframes.storyboard import StoryboardError, parse

CASES = Path(__file__).resolve().parent.parent / "evaluations" / "cases"
GOOD = CASES / "sky-good"


def read(case, name):
    return (CASES / case / name).read_text(encoding="utf-8")


def codes(findings, level=None):
    return {f.code for f in findings if level in (None, f.level)}


def board(md=None, script=None):
    return Storyboard(parse(md or read("sky-good", "storyboard.md")), estimate_words(narration_text(script or read("sky-good", "script.md"))))


@pytest.fixture
def good(tmp_path):
    return Path(shutil.copytree(GOOD, tmp_path / "sky"))


# ---------------------------------------------------------------- the good case passes, the bad ones do not
@pytest.mark.parametrize("stage", ["research", "story", "script", "look"])
def test_good_case_is_structurally_complete(good, stage):
    assert codes(check_stage(good, stage), "error") == set()


def test_good_storyboard_is_drawable():
    assert codes(check_storyboard(board()), "error") == set()


def test_form_filled_storyboard_is_rejected():
    """The storyboard that the previous checks approved: shots, moods and energy, and nothing to look at."""
    found = check_storyboard(board(read("sky-form", "storyboard.md"), read("sky-form", "script.md")))
    assert sum(f.code == "undrawable" for f in found) >= 9


def test_long_words_without_a_picture_are_rejected():
    found = check_storyboard(board(read("rich-words", "storyboard.md")))
    assert "no-content" in codes([f for f in found if "hook" in f.where], "error")
    assert "undrawable" in codes([f for f in found if "luz" in f.where], "error")


def test_form_filled_script_lacks_the_real_decisions(tmp_path):
    d = new_project(tmp_path, "sky")
    (d / "script.md").write_text(read("sky-form", "script.md"), encoding="utf-8")
    assert "undecided" in codes(check_stage(d, "script"), "error")
    assert "telegraphic" in codes(check_script(read("sky-form", "script.md")))


def test_declared_protagonist_must_exist_in_the_script():
    story = read("sky-good", "story.md").replace("Protagonist: none", "Protagonist: un rayo de luz azul")
    assert "unused-premise" in codes(check_story(story, read("sky-form", "script.md")), "error")
    assert "unused-premise" not in codes(check_story(story, "## Narration\nEste rayo salió del sol."))


def test_story_needs_real_alternatives_and_steps():
    md = read("sky-good", "story.md")
    one = re.sub(r"- Follow the sunset.*\n", "", md)
    same = re.sub(r"- Follow the sunset.*\n", re.search(r"- Thought experiment.*\n", md).group(0), md)
    assert "one-idea" in codes(check_story(one)) and "same-idea" in codes(check_story(same))
    stuck = re.sub(r"^2\. .*$", "2. A lit ground can have a black sky: daylight and blue sky are not the same thing.", md, flags=re.MULTILINE)
    assert "no-progress" in codes(check_story(stuck))


def test_research_needs_sources_and_backs_every_figure():
    assert codes(check_research("## Facts\n- a | b\n")) == {"facts"}
    assert "no-source" in codes(check_research("## Facts\n- a thing | https://x.org\n- another | README.md\n- a third | everybody knows\n"))
    # an image, a component or a script of the repository is as much a source as its README
    assert not check_research("## Facts\n- a | assets/slime.png\n- b | App.tsx line 40\n- c | engine/grid.rs\n")
    md = read("sky-good", "script.md").replace("El rojo pasa", "El 97 rojo pasa")
    assert "unsourced-number" in codes(check_script(md, research_md=read("sky-good", "research.md")), "error")


def test_art_direction_and_code_must_agree():
    art, look = read("sky-good", "art.md"), read("sky-good", "look.py")
    assert check_art(art, look) == []
    assert "look-differs" in codes(check_art(art, look.replace("#e0603a", "#ff0000")), "error")
    assert "colour-role" in codes(check_art(art.replace("direct: what comes straight from the sun when the rest is lost", "")), "error")


@pytest.mark.parametrize("text,code", [
    ("Hola a todos, hoy les traigo algo.", "slow-open"),
    ("Este gato vuela. Y luego aterriza. Y también canta.", "additive"),
    ("Tiene luces, cámaras, motores, alas y sirenas, y pesa poco.", "list"),
    ("Mira este motor. Esto lo cambia todo.", "stock-phrase"),
    ("Mira esto. Comenta 'GUIA' y te la paso.", "engagement-bait"),
    ("Look at this. Comment YES below.", "engagement-bait"),
    ("Look at this. Tag a friend.", "engagement-bait"),
    ("El motor gira pero falla. " * 40, "length"),
])
def test_script_problems_in_any_topic(text, code):
    assert code in codes(check_script(f"## Narration\n{text}\n"))


def test_no_formula_is_imposed():
    """No quota of turns, hook types, call to action or words per sentence."""
    text = "Una mañana de marzo alguien abrió el cajón de los juegos de su infancia, y encontró uno que ya no se puede encender en ningún sitio, " \
           "porque el servidor que daba permiso dejó de existir hace dos años sin que nadie avisara."
    assert codes(check_script(f"## Narration\n{text}\n## Call to action\nnone: the silence after the drawer closes is the ending\n")) == {"undecided"}


# ---------------------------------------------------------------- executable storyboard
def test_storyboard_follows_words_offsets_and_continuation_lines():
    b = board()
    w = next(x for x in b.words if x.text == "El")
    assert b.beats[0].end == b.beats[1].start == pytest.approx(w.start - 0.08, abs=1e-3)
    assert "completely black, with stars" in b.beats[0].get("picture")
    early = board(read("sky-good", "storyboard.md").replace("- Carries: Ground, tree and sun", "- Offset: -0.5\n- Carries: Ground, tree and sun"))
    assert early.beats[1].start == pytest.approx(w.start - 0.58, abs=1e-3)
    assert b.beats[1].shot == "wide" and b.beats[1].transition == "cut"  # nothing has to be filled in


def test_storyboard_reports_every_mistake_at_once():
    md = read("sky-good", "storyboard.md").replace("- Hold: 1.8", "- Shot: huge\n- Camera: fly").replace('"El rojo pasa"', '"banana"')
    with pytest.raises(StoryboardError) as e:
        board(md)
    assert all(x in str(e.value) for x in ("huge", "fly", "banana"))


def test_nothing_is_added_that_nobody_decided(tmp_path):
    """An undrawn scene is text, not a character; cuts bring no sound, and there is no ambience by default."""
    b = board(read("sky-good", "storyboard.md").replace("- Hold: 1.8", "- Sound: thud (peak)").replace("- Happens: The band", "- Transition out: whip-left\n- Happens: The band"))
    html = compile_hyperframes(b.build(), tmp_path).read_text(encoding="utf-8")
    assert "not drawn yet" in html and "_eyes" not in html
    design = b.sound_design()
    assert [(c.sound, c.align, c.t) for c in design.cues] == [("thud", "peak", b.beats[-1].start)] and design.ambience is None


def test_acting_carries_mood_between_scenes():
    md = '### Scene 1 - a · "Si la"\n- Acting: happy; sad on "negro"; oven: angry\n### Scene 2 - b · "El aire"\n- Acting: droop on "luz"\n'
    b = board(md)
    b._acting_for(b.beats[0], "lead")
    assert b._mood_before(b.beats[1], "lead") == "sad" and b._mood_before(b.beats[1], "oven") == "angry"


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


def test_projects_are_compared(good, capsys):
    shutil.copytree(good, good.parent / "other")
    assert main(["check", str(good)]) == 0
    out = capsys.readouterr().out
    assert "other was also carried by 'discovery'" in out and "opens with the same words" in out


def test_stale_quotes_and_length_are_reported():
    good = read("sky-good", "script.md")
    old = good.replace("## Voice direction\n", "## Voice direction\nSlow on «una frase que ya no existe».\n")
    assert "stale-direction" in codes(check_script(old)) and "stale-direction" not in codes(check_script(good))
    spoken = good.replace("## Voice direction\n", "## Voice direction\nPronunciación: Dragon Age, «dragon éich».\n")
    assert "stale-direction" not in codes(check_script(spoken))
    assert any("cut at least" in f.message for f in check_script(good, max_seconds=10))
    assert "length" in codes(check_storyboard(board(), max_seconds=20)) and "length" not in codes(check_storyboard(board(), max_seconds=60))


def test_length_setting_reads_minutes_and_seconds():
    from vectorframes.story import parse_length
    assert parse_length("up to 60 s") == 60
    assert parse_length("45 seconds") == 45
    assert parse_length("5 min") == 300          # was read as 5 s before
    assert parse_length("3 min 30 s") == 210
    assert parse_length("1:30") == 90
    assert parse_length("1,5 minutos") == 90
    assert parse_length("") == 60
