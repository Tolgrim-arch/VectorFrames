"""A style that the user asks for by name reaches the agent, whatever the agent is."""

import re

import pytest

from vectorframes import skills, styles
from vectorframes.cli import main
from vectorframes.guide import status
from vectorframes.project import project_look
from vectorframes.svgfile import illustration, svg_text

ASK = "Usa el estilo Vecinos para crear un video de por qué nadie actualiza un viernes"


@pytest.mark.parametrize("request_,found", [
    (ASK, "vecinos"), ("usa el estilo [vecinos] para un short", "vecinos"), ("un video con el estilo de «Vecinos»", "vecinos"), ("make it in the Vecinos style", "vecinos"), ("style: Neighbours", "vecinos"),
    ("Usa el estilo vector-irasutoya para crear un video de Redis", "vector-irasutoya"), ("con el estilo Vector Irasutoya", "vector-irasutoya"), ("un short en estilo de Irasutoya", "vector-irasutoya"), ("qué es Irasutoya y quién lo dibuja", ""),
    ("un video sobre los vecinos de mi calle", ""), ("un video con estilo para mis vecinos", ""), ("estilo retro", ""), ("", ""),
])
def test_the_request_names_a_style(request_, found):
    assert styles.named_in(request_) == found


def test_a_request_that_mixes_everything_keeps_both_styles_and_every_tool(tmp_path, monkeypatch, capsys):
    said = "mezcla el estilo mano gigante, movimientos vivos, pixelbeat, shaders, deformaciones, handmade y vector-irasutoya, todo en un solo video"
    assert set(styles.all_named_in(said)) == {"pixelbeat", "vector-irasutoya"}
    monkeypatch.chdir(tmp_path)
    assert main(["new", "mezcla", "--request", said]) == 0
    d = tmp_path / "projects" / "mezcla"
    tools = next(x for x in (d / "brief.md").read_text(encoding="utf-8").splitlines() if x.startswith("- Tools:"))
    for one in ("Mano Gigante", "Movimientos Vivos", "Shaders", "Deformación Elástica", "Hecho a Mano"):
        assert one in tools
    assert set(styles.all_of(d)) == {"pixelbeat", "vector-irasutoya"}
    video = (d / "video.py").read_text(encoding="utf-8")
    assert "@v.scene" in video and (d / "beats.md").is_file() and not (d / "script.md").exists()
    assert main(["preview", "mezcla", "--beats", "0"]) == 0
    capsys.readouterr()


def test_new_applies_the_style_and_the_drawing_stages_wait_for_it(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert main(["new", "viernes", "--request", ASK]) == 0
    assert "Style: vecinos" in capsys.readouterr().out
    d = tmp_path / "projects" / "viernes"
    assert "style vecinos" in str(status(d))
    assert "def person(" in (d / "look.py").read_text(encoding="utf-8")
    assert any("styles vecinos" in c for c in skills.missing_reads(d, ["vf-art-direction"]))
    assert not any("styles vecinos" in c for c in skills.missing_reads(d, ["vf-scriptwriting"]))
    assert main(["styles", "Vecinos", "--project", "viernes"]) == 0
    assert "What never changes" in capsys.readouterr().out
    assert not any("styles vecinos" in c for c in skills.missing_reads(d, ["vf-art-direction"]))


def test_a_project_that_exists_takes_a_style_without_losing_its_look(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    for name in ("empty", "drawn"):
        main(["new", name, "--request", "un video"])
        brief = tmp_path / "projects" / name / "brief.md"
        brief.write_text(re.sub(r"^- Style:.*\n", "", brief.read_text(encoding="utf-8"), flags=re.MULTILINE), encoding="utf-8")     # made before styles existed
        assert styles.of(brief.parent) == ""
    mine = tmp_path / "projects" / "drawn" / "look.py"
    mine.write_text('PALETTE = {"sea": "#123456"}\n', encoding="utf-8")
    for name in ("empty", "drawn"):
        assert main(["styles", "vecinos", "--project", name]) == 0
        assert styles.of(tmp_path / "projects" / name) == "vecinos"
    assert "#123456" in mine.read_text(encoding="utf-8")
    assert "def person(" in (tmp_path / "projects" / "empty" / "look.py").read_text(encoding="utf-8")


def test_an_unknown_style_says_which_ones_exist(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert main(["new", "x", "--style", "acuarela"]) == 2
    assert "vecinos" in capsys.readouterr().err
    assert not (tmp_path / "projects" / "x").exists()


@pytest.mark.parametrize("name", list(styles.names()))
def test_every_style_is_complete_and_its_pieces_draw(name):
    home, readme = styles.HOME / name, (skills.ROOT / "README.md").read_text(encoding="utf-8")
    assert len(styles.names()[name]["description"]) > 40 and len((home / "STYLE.md").read_bytes()) < skills.MAX_BYTES
    assert f"styles/{name}/STYLE.md" in readme
    for image in re.findall(rf"styles/{name}/images/[\w.-]+", readme):
        assert (skills.ROOT / image).is_file(), image
    look = project_look(home)
    assert look.STYLEFRAMES == {}                                              # each video draws its own frames


def test_the_backgrounds_and_people_of_vecinos_render():
    look = project_look(styles.HOME / "vecinos")
    for background in (look.street(), look.room()):
        who = look.person("ana", 540, body="woman_slim").feel("happy").element(1)
        assert "<svg" in svg_text(illustration(*background, who, height=1920), 0.5)


def test_the_places_and_people_of_vector_irasutoya_render():
    look = project_look(styles.HOME / "vector-irasutoya")
    for place in (look.stage(), look.room(), look.room(night=True), look.town(), look.town(night=True), look.page()):
        assert "<svg" in svg_text(illustration(place, look.person("ana", 540).feel("happy").element(1), height=1920), 0.5)
