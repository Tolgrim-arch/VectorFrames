"""Skills registry, consultation, modes and the review rounds that replace human approval."""

import json
import re
import shutil
from pathlib import Path

import pytest

from vectorframes import gates, skills
from vectorframes.cli import main
from vectorframes.guide import status
from vectorframes.project import TEMPLATES, animatic, new_project, stamp

ROOT = Path(__file__).resolve().parent.parent
GOOD = ROOT / "evaluations" / "cases" / "sky-good"
QUOTES = ["Si la Tierra no tuviera aire", "Incluso a mediodía", "El rojo pasa casi de largo", "El azul se desvía una y otra vez", "luz del sol que cambió de camino",
          "Esta tarde, cuando se ponga naranja", "Air is transparent", "Thought experiment", "The payoff is that the same answer", "Alguien que lo descubrió hace poco"]


@pytest.fixture
def proj(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return Path(shutil.copytree(GOOD, tmp_path / "projects" / "sky").relative_to(tmp_path))


def consult(d, *names):
    for n in names or skills.registry()["skills"]:
        skills.read(n, None, d)
        for ref in skills.registry()["skills"][n]["references"]:
            skills.read(n, ref, d)


def fill(path, defects="", quotes=QUOTES):
    """Answer a review as a careful reviewer would, so that the machinery can be tested."""
    md, n = path.read_text(encoding="utf-8"), iter(range(99))

    def answer(_):
        i = next(n)
        return f'- Answer: Observation number {i} about this exact part of the text.\n- Evidence: "{quotes[i % len(quotes)]}"'

    md = re.sub(r"- Answer:\n- Evidence:", answer, md).replace("- Reviewer:", "- Reviewer: independent").replace("- Weakest part:", f'- Weakest part: "{quotes[-1]}" is flat')
    path.write_text(md + defects, encoding="utf-8")


DEFECT = """
### The red ray is told before it is seen
- Where: "El rojo pasa casi de largo"
- Origin: story
- Impact: the viewer has no question left when the picture arrives
- Fix: let the picture cross first
- Status: {}
"""


# ---------------------------------------------------------------- registry
def test_registry_references_and_pointers_agree():
    assert skills.check() == []


def test_check_notices_what_would_hide_a_skill(tmp_path, monkeypatch):
    home, ptr = tmp_path / ".claude" / "skills", tmp_path / ".agents" / "skills"
    shutil.copytree(skills.HOME, home)
    shutil.copytree(skills.POINTERS, ptr)
    for k, v in (("ROOT", tmp_path), ("HOME", home), ("POINTERS", ptr)):
        monkeypatch.setattr(skills, k, v)
    assert skills.check() == []
    (home / "vf-extra").mkdir()
    (home / "vf-extra" / "SKILL.md").write_text("---\nname: vf-extra\n---\n", encoding="utf-8")
    (home / "vf-research" / "references" / "loose.md").write_text("x" * 13000, encoding="utf-8")
    (home / "vf-storytelling" / "references" / "shapes.md").unlink()
    f = home / "vf-video-build" / "SKILL.md"
    f.write_text(f.read_text(encoding="utf-8").replace("description: Use", "description: Always use") + "\nSee `references/ghost.md` and `vf-ghost`.\n", encoding="utf-8")
    text = "\n".join(skills.check())
    for hint in ("vf-extra: has a folder", "loose.md is not registered", "split it", "shapes.md does not exist", "ghost.md", "vf-ghost", "missing or stale"):
        assert hint in text, hint


def test_commands_named_in_the_documents_exist(capsys):
    with pytest.raises(SystemExit):
        main(["--help"])
    known = set(re.search(r"\{([\w,-]+)\}", capsys.readouterr().out).group(1).split(","))
    docs = [*skills.HOME.rglob("*.md"), ROOT / "AGENTS.md", ROOT / "README.md"]
    for f in docs:
        used = set(re.findall(r"python -m vectorframes ([a-z]+)", f.read_text(encoding="utf-8")))
        assert used <= known, f"{f}: {used - known}"


def test_templates_do_not_teach_or_contradict():
    """A template names decisions; the fields that used to be filled mechanically are gone, and every heading checked is there."""
    text = "\n".join(TEMPLATES.values())
    for old in ("Energy", "Joint", "Acting", "Send-to-a-friend", "Story engine", "GATE", "bold_pop"):
        assert old not in text
    from vectorframes.story import _ART, _STORY

    assert all(f"## {t}" in TEMPLATES["story.md"] for t in _STORY) and all(f"## {t}" in TEMPLATES["art.md"] for t in _ART)


def test_instructions_never_send_the_agent_to_the_user_for_taste():
    for f in (*skills.HOME.rglob("SKILL.md"), ROOT / "AGENTS.md", ROOT / "README.md"):
        text = f.read_text(encoding="utf-8")
        assert not re.search(r"approval gates|\bGATE \d|Ask for feedback|ask: \"Do you|You approve it", text), f


# ---------------------------------------------------------------- consultation
def test_read_prints_the_skill_and_records_its_version(proj, capsys):
    assert main(["read", "vf-storytelling", "--project", "sky"]) == 0
    out = capsys.readouterr().out
    assert "# Storytelling" in out and "ALWAYS: python -m vectorframes read vf-storytelling shapes" in out and "[end of vf-storytelling" in out
    log = json.loads((proj / "production.json").read_text(encoding="utf-8"))
    assert log["reads"][0]["doc"] == "vf-storytelling" and len(log["reads"][0]["version"]) == 12
    assert main(["read", "vf-nope"]) == 2 and main(["read", "vf-research", "nope"]) == 2


def test_a_gate_does_not_open_without_its_knowledge(proj, capsys):
    assert main(["critique", "sky", "script"]) == 2
    assert "read vf-storytelling shapes" in capsys.readouterr().err
    consult(proj)
    assert main(["critique", "sky", "script"]) == 0


def test_a_gate_does_not_open_on_an_incomplete_deliverable(proj, capsys):
    consult(proj)
    (proj / "research.md").write_text("## Facts\n", encoding="utf-8")
    assert main(["critique", "sky", "script"]) == 2
    assert "structural errors" in capsys.readouterr().err


# ---------------------------------------------------------------- rounds
def test_blank_ticked_and_invented_reviews_do_not_pass(proj):
    consult(proj)
    p = gates.critique(proj, "script")
    assert gates.gate(proj, "script").state == "incomplete"
    p.write_text(p.read_text(encoding="utf-8").replace("- Answer:", "- Answer: yes, it is met").replace("- Evidence:", "- Evidence: ok"), encoding="utf-8")
    assert any("not a tick" in x for x in gates.gate(proj, "script").problems)
    p.unlink()
    fill(gates.critique(proj, "script"), quotes=["una frase que no está en el guion"])
    assert any("evidence must quote" in x for x in gates.gate(proj, "script").problems)


def test_a_quote_still_counts_after_its_defect_is_corrected(tmp_path, monkeypatch):
    """The evidence of a defect is the text that the correction removes."""
    monkeypatch.chdir(tmp_path)
    d = new_project(Path("projects"), "snap", request="x")
    consult(d)
    bad = "esta frase defectuosa desaparece al corregir"
    (d / "script.md").write_text(f"## Narration\n{bad}\n", encoding="utf-8")
    fill(gates.critique(d, "script"), DEFECT.format("open"), quotes=[bad])
    (d / "script.md").write_text("## Narration\notra cosa distinta\n", encoding="utf-8")
    assert not any("must quote" in x for x in gates.gate(d, "script").problems)


def test_defects_force_a_correction_and_another_round(proj):
    consult(proj)
    fill(gates.critique(proj, "script"), DEFECT.format("fixed"))
    assert any("round 1 cannot" in x for x in gates.gate(proj, "script").problems)
    (proj / "reviews" / "script-1.md").unlink()
    fill(gates.critique(proj, "script"), DEFECT.format("open"))
    g = gates.gate(proj, "script")
    assert g.state == "open" and g.origin == "story" and "starting at the story stage" in g.todo
    with pytest.raises(RuntimeError, match="have not changed"):
        gates.critique(proj, "script")
    f = proj / "story.md"
    f.write_text(f.read_text(encoding="utf-8").replace("treat all colours alike.", "treat all colours alike, which is seen first."), encoding="utf-8")
    p = gates.critique(proj, "script")
    assert "The red ray is told" in p.read_text(encoding="utf-8")
    fill(p)
    assert any("status must start with" in x for x in gates.gate(proj, "script").problems)  # the old defect has to be looked at again
    p.write_text(re.sub(r"- Status: <!--.*?-->", "- Status: fixed", p.read_text(encoding="utf-8")), encoding="utf-8")
    assert gates.gate(proj, "script").passed
    f.write_text(f.read_text(encoding="utf-8") + "\nmore\n", encoding="utf-8")
    assert gates.gate(proj, "script").state == "stale"


def test_using_up_the_budget_is_not_an_approval(proj):
    consult(proj)
    b = proj / "brief.md"
    fill(gates.critique(proj, "script"), DEFECT.format("unresolved, ships: the picture cannot go first in this story"))
    assert any("budget left" in x for x in gates.gate(proj, "script").problems)
    b.write_text(b.read_text(encoding="utf-8").replace("rounds: 3", "rounds: 1"), encoding="utf-8")
    g = gates.gate(proj, "script")
    assert g.passed and g.known == ["The red ray is told before it is seen: the picture cannot go first in this story"]
    r = proj / "reviews" / "script-1.md"
    r.write_text(r.read_text(encoding="utf-8").replace("unresolved, ships", "unresolved, blocks"), encoding="utf-8")
    assert gates.gate(proj, "script").state == "blocked"
    r.write_text(r.read_text(encoding="utf-8").replace("unresolved, blocks: the picture cannot go first in this story", "open"), encoding="utf-8")
    g = gates.gate(proj, "script")
    assert g.state == "open" and "not an approval" in g.todo
    report = gates.production_report(proj)
    assert "script: open, 1 round(s)" in report and "not that it was applied" in report


# ---------------------------------------------------------------- modes
def test_only_the_modes_that_ask_wait_for_the_user(proj):
    consult(proj)
    b = proj / "brief.md"
    fill(gates.critique(proj, "script"))
    assert gates.gate(proj, "script").passed
    b.write_text(b.read_text(encoding="utf-8").replace("Mode: autonomous", "Mode: assisted").replace("approval at:", "approval at: look"), encoding="utf-8")
    assert gates.gate(proj, "script").passed
    b.write_text(b.read_text(encoding="utf-8").replace("Mode: assisted", "Mode: supervised"), encoding="utf-8")
    assert gates.gate(proj, "script").state == "approval"
    gates.approve(proj, "script", "me gusta")
    assert gates.gate(proj, "script").passed
    b.write_text(b.read_text(encoding="utf-8").replace("Mode: supervised", "Mode: banana"), encoding="utf-8")
    assert status(proj).stage == "brief" and "banana" in status(proj).problems[0]


def test_new_projects_are_autonomous_unless_asked(tmp_path):
    assert gates.mode(new_project(tmp_path, "a")) == "autonomous"
    d = new_project(tmp_path, "b", ask="script,storyboard")
    assert gates.mode(d) == "assisted" and gates.asks_user(d, "storyboard") and not gates.asks_user(d, "look")


def test_camera_and_sound_tweaks_do_not_reopen_the_storyboard(proj):
    f, lock = proj / "storyboard.md", ["storyboard.md#prose"]
    before = gates.digest(proj, lock)
    f.write_text(f.read_text(encoding="utf-8").replace("- Hold: 1.8", "- Hold: 2\n- Camera: push-in"), encoding="utf-8")
    assert gates.digest(proj, lock) == before
    f.write_text(f.read_text(encoding="utf-8").replace("The sun is huge", "The sun is tiny"), encoding="utf-8")
    assert gates.digest(proj, lock) != before


# ---------------------------------------------------------------- the whole way, without anybody approving anything
def test_autonomous_production_reaches_the_voice_without_the_user(proj, capsys):
    """Everything except the recording is done with estimated times; the user is only asked for the voice."""
    assert "vf-storytelling" not in " ".join(status(proj).read)
    consult(proj)
    assert status(proj).stage.startswith("review of script")
    fill(gates.critique(proj, "script"))
    st = status(proj)
    assert st.stage.startswith("review of plan") and "voice-over" in st.waiting
    for draw in ("look", "boards"):  # nothing is drawn before the written storyboard is reviewed
        assert main([draw, "sky"]) == 2 and "written storyboard" in capsys.readouterr().err
    fill(gates.critique(proj, "plan"), quotes=[b.get(k)[:60].rsplit(" ", 1)[0] for b in animatic(proj)[0].beats for k in ("picture", "happens", "says")])
    assert gates.gate(proj, "plan").passed, gates.gate(proj, "plan").problems
    assert status(proj).stage == "styleframes"
    (proj / "review").mkdir()
    stamp(proj, "look")
    fill(gates.critique(proj, "look"), quotes=["An old astronomical plate that turns out to be a window", "One plain, one tree and one sun", "Hard silhouettes with no outline",
                                               "Horizon at one third from the bottom", "light travels straight and at once", "whole at first, then split", "No character of light with a face",
                                               "sky without air", "only light that has been deflected"])
    assert gates.gate(proj, "look").passed, gates.gate(proj, "look").problems
    assert status(proj).stage == "storyboard drawings"
    stamp(proj, "boards")
    fill(gates.critique(proj, "storyboard"), quotes=[b.get(k)[:60].rsplit(" ", 1)[0] for b in animatic(proj)[0].beats for k in ("picture", "happens", "says")])
    assert gates.gate(proj, "storyboard").passed, gates.gate(proj, "storyboard").problems
    f = proj / "storyboard.md"
    text = f.read_text(encoding="utf-8")
    f.write_text(text.replace("The sun is huge", "The sun is tiny"), encoding="utf-8")   # what the drawings correct is judged on the drawings
    assert gates.gate(proj, "plan").passed and gates.gate(proj, "storyboard").state == "stale"
    f.write_text(text, encoding="utf-8")
    st = status(proj)
    assert st.stage == "voice-over" and "only thing missing" in st.todo
    assert main(["voice", "sky"]) == 0
    out = capsys.readouterr().out
    assert "Solo necesito la voz" in out and "Dirección de voz" in out and "azotea" in out


def test_local_voice_engine_is_used_only_if_configured(proj, monkeypatch):
    from vectorframes.project import find_voice, tts_command

    monkeypatch.delenv("VECTORFRAMES_TTS", raising=False)
    assert tts_command(proj) == ""
    (proj.parent / "studio.json").write_text(json.dumps({"tts": "cp {text} {out}"}), encoding="utf-8")
    assert main(["voice", "sky"]) == 0
    said = find_voice(proj).read_text(encoding="utf-8")
    assert said.startswith("Si la Tierra") and "[pausa]" not in said
    find_voice(proj).unlink()
    monkeypatch.setenv("VECTORFRAMES_TTS", "false")
    assert main(["voice", "sky"]) == 2


def test_a_passed_gate_does_not_open_another_round_by_accident(proj):
    consult(proj)
    fill(gates.critique(proj, "script"))
    assert gates.gate(proj, "script").passed
    with pytest.raises(RuntimeError, match="already passed"):
        gates.critique(proj, "script")
    assert gates.critique(proj, "script", over_budget=True).name == "script-2.md"


def test_a_question_added_later_does_not_reopen_a_review(proj, monkeypatch):
    consult(proj)
    path = gates.critique(proj, "script")
    fill(path)
    assert gates.gate(proj, "script").passed
    real = gates.questions
    monkeypatch.setattr(gates, "questions", lambda g: [*real(g), ("brand-new", "Does it do the new thing?")])
    assert gates.gate(proj, "script").passed
    text = path.read_text(encoding="utf-8")
    old = re.sub(r" questions=\S+", "", text)                                 # written before the ids were kept
    path.write_text(old, encoding="utf-8")
    assert gates.gate(proj, "script").passed
    qid = real("script")[0][0]                                                # deleting a question is not answering it
    path.write_text(re.sub(rf"### \[{qid}\].*?(?=^##)", "", text, flags=re.MULTILINE | re.DOTALL), encoding="utf-8")
    assert any(f"[{qid}]" in p for p in gates.gate(proj, "script").problems)
