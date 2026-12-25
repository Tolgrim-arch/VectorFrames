"""The named tools: recognised in a request, written in the brief, explained, and shown in README.md."""

import re
from pathlib import Path

import pytest

from vectorframes import catalog
from vectorframes.charts import _value, short
from vectorframes.cli import load, main
from vectorframes.project import new_project
from vectorframes.skills import missing_reads

ROOT = Path(__file__).parents[1]
SOUND = {"musica-original", "efectos-de-sonido"}


@pytest.mark.parametrize("request_, tools", [
    ("Haz un video y que una mano gigante se lleve la palabra", ["Mano Gigante"]),
    ("Usa la MANO GIGANTE y los graficos animados para los precios", ["Mano Gigante", "Gráficos Animados"]),
    ("Use the giant hand to swap the word", ["Mano Gigante"]),
    ("Un video sobre las partículas subatómicas", []),
    ("Usa el estilo Vecinos para un video sobre la metamorfosis de las mariposas", []),
    ("Usa partículas al final", ["Partículas"]),
    ("Utiliza Zoom al País para una animación de acercarse a México", ["Mapa Animado"]),
    ("utiliza vuelo por el globo para ir de Lima a Madrid", ["Globo Terráqueo"]),
    ("Utiliza la goma gigante para una animación de borrar las palabras finales", ["Goma Gigante"]),
    ("Utiliza la Mano Gigante con la lupa para leer el contrato", ["Mano Gigante", "Lupa Gigante"]),
    ("Usa a Makima para explicar el precio", ["Makima"]),
    ("Haz un video con Makima y la mano gigante", ["Mano Gigante", "Makima"]),
    ("Haz un comercial con los ShapeGuys: una zanahoria y un bolso", ["ShapeGuys"]),
    ("Haz una lluvia de billetes sobre la oficina", ["Efectos de Celebración"]),
    ("Un video sobre Makima y el final del manga", []),
])
def test_a_request_names_its_tools(request_, tools):
    assert catalog.named_in(request_) == tools


def test_no_two_tools_answer_to_the_same_name():
    calls = [c for t in catalog.TOOLS for c in catalog._calls(t)]
    assert len(calls) == len(set(calls))


def test_the_brief_keeps_the_tools_until_they_are_read(tmp_path):
    p = new_project(tmp_path, "corto", request="Usa la Mano Gigante para llevarse la palabra")
    assert "- Tools: Mano Gigante\n" in (p / "brief.md").read_text(encoding="utf-8")
    assert any("tools mano-gigante" in c for c in missing_reads(p, ["vf-video-build"]))
    assert catalog.missing(p, ["vf-research"]) == []
    catalog.read("mano gigante", p)
    assert catalog.missing(p, ["vf-video-build"]) == []


def test_a_tool_is_added_to_a_brief_from_before_the_names(tmp_path):
    p = new_project(tmp_path, "viejo", request="un video")
    brief = p / "brief.md"
    brief.write_text(re.sub(r"^- Tools:.*\n", "", brief.read_text(encoding="utf-8"), flags=re.MULTILINE), encoding="utf-8")
    catalog.read("Partículas", p)
    catalog.read("particles", p)
    assert brief.read_text(encoding="utf-8").count("- Tools: Partículas\n") == 1


def test_an_unknown_tool_lists_the_real_ones(capsys):
    with pytest.raises(ValueError, match="Mano Gigante"):
        catalog.pick("Pie Gigante")
    assert main(["tools"]) == 0 and "Mano Gigante" in capsys.readouterr().out


@pytest.mark.parametrize("tool", catalog.TOOLS, ids=lambda t: t.slug)
def test_every_tool_is_explained_and_shown(tool):
    assert len(catalog.read(tool.slug)) > 300
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert tool.name in readme
    asked = [tool.name in catalog.named_in(q) for q in re.findall(r'\*"(.+?)"\*', readme)]
    assert any(asked), f"README.md has no request that calls {tool.name}"
    if tool.slug not in SOUND:
        assert f"docs/images/tools/{tool.slug}" in readme


def test_the_pictures_of_the_readme_exist_and_every_visual_tool_has_a_scene():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    pictures = re.findall(r"docs/images/tools/[\w./-]+", readme)
    assert pictures and all((ROOT / p).is_file() for p in pictures)
    scenes = [s.id for s in load(str(ROOT / "examples" / "tools.py")).scenes]
    assert sorted(scenes) == sorted(t.slug for t in catalog.TOOLS if t.slug not in SOUND)


def test_a_figure_on_its_way_has_no_more_decimals_than_its_value():
    said = [t.text for t in _value("v", 13.5, short, 0, 1, 0, size=30).children]
    assert said[-1] == "13.5" and all(len(s.partition(".")[2]) <= 1 for s in said)


def test_a_whole_request_leads_to_its_tool():
    assert catalog.pick("utiliza zoom al país para mostrar México").name == "Mapa Animado"
    with pytest.raises(ValueError, match="no tool"):
        catalog.pick("Utiliza Zoom al País y Vuelo por el Globo")
