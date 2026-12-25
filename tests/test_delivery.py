"""What was delivered owes nothing, what did not change is not painted again, and `pytest` finds its own environment."""

import json
import subprocess
import sys
import time
from pathlib import Path

import pytest

from vectorframes import beats, delivery
from vectorframes.cli import main
from vectorframes.guide import status

ROOT = Path(__file__).resolve().parent.parent
FACTS = "## Facts\n" + "\n".join(f"- fact {i} | https://example.com/{i} | 2026-12-25" for i in range(3))
MAP = "## Question\nq\n## Tempo\n- 120\n## Map\n- 0..4: a gear | a clack\n- 4..8: a light | a bell\n- 8..16: both | all\n## Loop\nit closes"


@pytest.fixture
def drawn(tmp_path, monkeypatch):
    """A pulse project with its video, not reviewed."""
    monkeypatch.chdir(tmp_path)
    assert main(["new", "gear", "--style", "pixelbeat", "--request", "un engranaje"]) == 0
    d = Path("projects/gear")
    (d / "research.md").write_text(FACTS, encoding="utf-8")
    (d / "beats.md").write_text(MAP, encoding="utf-8")
    (d / "video.py").write_text((ROOT / "projects" / "disco-duro" / "video.py").read_text(encoding="utf-8"), encoding="utf-8")
    (d / "look.py").write_text((ROOT / "projects" / "disco-duro" / "look.py").read_text(encoding="utf-8"), encoding="utf-8")
    return d


def test_what_was_delivered_owes_nothing_until_it_changes(drawn, capsys):
    capsys.readouterr()
    assert main(["deliver", "gear", "--where", "Drive/gear.mp4", "--note", "with the test voice"]) == 0
    st = status(drawn)
    assert st.stage == "delivered" and "Drive/gear.mp4 (with the test voice)" in str(st) and "[ ]" not in str(st)
    capsys.readouterr()
    assert main(["status"]) == 0
    said = capsys.readouterr().out
    assert "gear: delivered" in said and "Nothing is owed" in said and "CHANGED" not in said
    (drawn / "research.md").write_text(FACTS + "\nmore", encoding="utf-8")                    # explains the video, does not make it
    assert status(drawn).stage == "delivered"
    f = drawn / "video.py"
    f.write_text(f.read_text(encoding="utf-8") + "\n# another\n", encoding="utf-8")
    assert status(drawn).stage != "delivered" and "changed since" in str(status(drawn))
    assert main(["status"]) == 0 and "CHANGED SINCE: python -m vectorframes status gear" in capsys.readouterr().out


def test_who_had_the_script_and_wants_the_video_is_owed_it(drawn):
    delivery.deliver(drawn)
    brief = drawn / "brief.md"
    brief.write_text(brief.read_text(encoding="utf-8").replace("- Deliver: video", "- Deliver: script"), encoding="utf-8")
    assert delivery.last(drawn) is None


def test_a_render_of_another_machine_is_known_and_a_draft_is_not_one(drawn):
    delivery.record(drawn, "rendered, quality draft")
    delivery.record(drawn, "rendered, quality standard, checks and reviews skipped")
    assert delivery.rendered(drawn) is None
    delivery.record(drawn, "rendered, quality standard")
    st = status(drawn)
    assert st.stage == "delivery" and "in another machine" in st.todo and "deliver" in st.todo
    (drawn / "look.py").write_text("# other\n", encoding="utf-8")
    assert delivery.rendered(drawn) is None


def test_a_video_is_painted_once_while_nothing_changes(drawn, monkeypatch, capsys):
    capsys.readouterr()
    t0 = time.perf_counter()
    assert main(["status"]) == 0 and "not measured on this machine yet" in capsys.readouterr().out         # all the projects: at once
    assert time.perf_counter() - t0 < 5
    first = str(status(drawn))
    assert json.loads((drawn / "build" / "measured.json").read_text(encoding="utf-8"))["found"]["events"]
    monkeypatch.setattr(beats, "load", lambda script: pytest.fail("painted again"))
    assert str(status(drawn)) == first
    assert main(["status"]) == 0 and "not measured" not in capsys.readouterr().out
    monkeypatch.setattr(delivery, "_engine", lambda: "another VectorFrames")                                # an old measure says nothing of a new engine
    with pytest.raises(pytest.fail.Exception, match="painted again"):
        status(drawn)


def test_every_project_of_the_repository_answers_at_once():
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, "-m", "vectorframes", "status"], cwd=ROOT, capture_output=True, text=True, check=True)
    assert time.perf_counter() - t0 < 15 and "fizzpop: delivered" in r.stdout


def test_pytest_goes_on_inside_the_environment(monkeypatch):
    import conftest

    from vectorframes import __main__ as entry

    asked = []
    monkeypatch.delenv("PYTEST_XDIST_WORKER", raising=False)
    monkeypatch.setattr(entry, "venv_python", lambda root: Path("/venv/python"))
    monkeypatch.setattr(conftest.subprocess, "call", lambda cmd, **kw: asked.append(cmd) or 3)
    monkeypatch.setattr(conftest.os, "_exit", lambda rc: asked.append(rc))

    class Config:
        class invocation_params:
            args, dir = ("-q", "tests/x.py"), ROOT

        class pluginmanager:
            getplugin = staticmethod(lambda name: None)

    conftest.pytest_configure(Config)
    assert asked == [[str(Path("/venv/python")), "-m", "pytest", "-q", "tests/x.py"], 3]
