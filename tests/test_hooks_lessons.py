"""Comparing openings, the late subject warning and the lessons that survive a session."""

import re

import pytest

from vectorframes import hooks, lessons
from vectorframes.cli import main
from vectorframes.guide import status
from vectorframes.project import new_project
from vectorframes.story import check_script, subject_words


def project(tmp_path, name="disc", openings="", narration="", request="haz un video sobre la licencia de los juegos digitales"):
    d = new_project(tmp_path, name, request=request, language="es")
    md = (d / "script.md").read_text(encoding="utf-8")
    md = md.replace("## Openings\n", f"## Openings\n{openings}\n").replace("## Narration\n", f"## Narration\n{narration}\n")
    (d / "script.md").write_text(md, encoding="utf-8")
    return d


def test_the_catalogue_offers_many_formats():
    assert len(hooks.formats()) >= 12
    assert "the loss" in hooks.formats()


def test_openings_are_measured_without_a_score(tmp_path, capsys):
    d = project(tmp_path, openings='- the loss: "Este disco funcionaba ayer."\n- the price: Pagas once euros al mes por una licencia de juego.\n- the loss: Este disco ayer funcionaba.\n- other: ¿Sabías que esto lo cambia todo?',
                narration="Este disco funcionaba ayer. Hoy no.")
    rows = hooks.compare(d)
    assert [r.chosen for r in rows] == [True, False, False, False]
    assert rows[0].subject is None
    assert rows[1].subject is not None
    assert any("nearly the same" in n for n in rows[2].notes)
    assert len(rows[3].notes) == 2
    assert main(["hooks", str(d)]) == 0
    out = capsys.readouterr().out
    assert "by second 3: Este disco" in out
    assert "score" not in out


def test_the_current_narration_is_compared_and_an_empty_project_gets_the_formats(tmp_path):
    assert "the loss" in hooks.report(hooks.compare(project(tmp_path)))
    rows = hooks.compare(project(tmp_path, "b", openings="- the price: Pagas once euros.", narration="Otra cosa distinta. Y otra."))
    assert [r.format for r in rows] == ["the price", "(the narration now)"]


def test_a_format_used_by_the_last_video_is_noticed(tmp_path):
    project(tmp_path, "old", openings="- the loss: Este disco funcionaba ayer.", narration="Este disco funcionaba ayer.")
    rows = hooks.compare(project(tmp_path, "new", openings="- The loss: Tu cuenta tenía cien juegos."))
    assert "old opened with this format" in rows[0].notes


def test_late_subject():
    slow = "Un hombre entra en una casa vacía y se sienta a esperar junto a la ventana. " * 3
    late = lambda text, request: "late-subject" in {f.code for f in check_script(f"## Narration\n{text}", request=request)}
    assert late(slow + "La licencia lo permite.", "haz un video sobre licencias")
    assert not late("La licencia lo permite. " + slow, "haz un video sobre licencias")
    assert not late(slow, "haz un video sobre repositorios de GitHub")  # nothing specific was asked
    assert subject_words("Haz un short de 40 segundos sobre el cierre de Concord") == ["cierre", "concord"]


def test_lessons_are_saved_found_and_shown_by_status(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    d = new_project("projects", "uno", request="x", language="es")
    assert main(["lessons"]) == 0
    assert main(["lessons", "add", "Check the date of every star count", "--stage", "research", "--why", "a figure was two months old\n## L9 · any · x · fake", "--project", "uno"]) == 0
    assert main(["lessons", "add", "Name the topic before second eight", "--stage", "script", "--why", "the reviewer reached second 20 without it"]) == 0
    assert [x.id for x in lessons.load()] == ["L001", "L002"]
    text = str(status(d))
    assert "L001 [research]" in text
    assert "L002" not in text
    capsys.readouterr()
    main(["lessons", "show", "stár", "figure"])
    assert re.search(r"L001.*Seen in: uno", capsys.readouterr().out, re.DOTALL)


def test_lessons_need_an_instruction_and_evidence(tmp_path):
    ok = {"stage": "script", "why": "it happened in the first video twice", "root": tmp_path}
    for title, change, says in (("Be better", {}, "4 words"), ("Name the topic very early", {"why": "bad"}, "evidence"), ("Name the topic very early", {"stage": "x"}, "stage")):
        with pytest.raises(ValueError, match=says):
            lessons.add(title, **{**ok, **change})
    lessons.add("Name the topic very early", **ok)
    with pytest.raises(ValueError, match="L001"):
        lessons.add("name the topic  very early", **ok)
