"""A short about a repository: its figures come from GitHub or stay unknown, its request is recognised and its starter works without passing for the video."""

import json

import pytest

from vectorframes import beats, github, recipes
from vectorframes.elements import Text
from vectorframes.project import new_project
from vectorframes.repo_pieces import belt, count_up, repo_card, short
from vectorframes.technical import terminal

PAGE = {"full_name": "Ana/Cosa", "html_url": "https://github.com/Ana/Cosa", "description": "Hace cosas", "stargazers_count": 12999, "forks_count": 7, "license": {"spdx_id": "MIT"}, "created_at": "2026-01-02T03:04:05Z", "pushed_at": "2026-12-20T03:04:05Z"}


def web(**change):
    """A GitHub that answers from memory."""
    def get(url, accept):
        end = url.removeprefix(github.API + "/")
        name, _, what = end.partition("/")[0] + "/" + end.split("/")[1].split("?")[0], None, "/".join(end.split("/")[2:])
        if what == "":
            return {**PAGE, "full_name": name, "html_url": f"https://github.com/{name}", **change}, {}
        if what == "languages":
            return {"Python": 900, "C": 95, "Shell": 5}, {}
        if what == "readme":
            return "# Hola", {}
        if what.startswith("commits"):
            return [{}], {"link": f'<{url}&page=2>; rel="next", <{url}&page=341>; rel="last"'}
        if what.startswith("contributors"):
            return [{}], {}
        raise FileNotFoundError(what)
    return get


def refuses(url, accept):
    raise github.Refused("GitHub answered 403")


@pytest.mark.parametrize("ref", ["ana/cosa", "https://github.com/ana/cosa", "https://github.com/ana/cosa.git", "git@github.com:ana/cosa.git", "https://github.com/ana/cosa/issues/3"])
def test_a_repository_is_understood_however_it_is_written(ref):
    assert github.parse(ref) == "ana/cosa"


@pytest.mark.parametrize(("request_", "name"), [("un short del repo ana/cosa, que es tendencia", "ana/cosa"), ("mira https://github.com/ana/cosa.", "ana/cosa"), ("abierto 24/7 en github", ""), ("un short de gatos y/o perros", ""), ("5 repositorios de GitHub", "")])
def test_the_repository_named_in_a_request(request_, name):
    assert github.named_in(request_) == name


def test_the_figures_are_those_of_github_and_what_is_not_known_is_not_told():
    r, readme = github.fetch("ana/cosa", get=web(), today="2026-12-25")
    assert (r["stars"], r["license"], r["commits"], r["contributors"], r["release"], r["languages"], readme) == (12999, "MIT", 341, 1, None, {"Python": 90.0, "C": 9.5}, "# Hola")
    lines = github.rows(r)
    assert all(x.count("|") == 2 and x.endswith("| 2026-12-25") for x in lines) and any("12,999 stars" in x for x in lines)
    assert any("no licence" in x for x in github.rows(github.fetch("ana/cosa", get=web(license=None))[0]))
    assert github.rows(github.form("ana/cosa")) == []                                    # unknown is not "it has none"


def test_the_figures_go_to_the_film_and_to_a_section_of_the_research_that_is_rewritten(tmp_path):
    (tmp_path / "research.md").write_text("# Research\n\n## Facts\n- mine | x | y\n\n## Oddest true thing\nodd\n", encoding="utf-8")
    for _ in range(2):
        github.run(["ana/cosa", "leo/otra"], tmp_path, get=web())
    md = (tmp_path / "research.md").read_text(encoding="utf-8")
    assert md.count(github.SECTION) == 1 and "- mine | x | y" in md and "### leo/otra" in md
    assert [r["name"] for r in github.everyone(tmp_path)] == ["ana/cosa", "leo/otra"] and github.load(tmp_path)["stars"] == 12999
    github.run([], tmp_path, get=web(stargazers_count=5))                                # brought up to date, both
    assert [r["stars"] for r in github.everyone(tmp_path)] == [5, 5]


def test_when_the_network_refuses_a_form_is_left_and_what_was_known_stays(tmp_path):
    with pytest.raises(RuntimeError, match="Never write a figure from memory"):
        github.run(["ana/cosa"], tmp_path, get=refuses)
    f = tmp_path / github.FILE
    assert github.load(tmp_path)["stars"] is None
    f.write_text(json.dumps({**github.load(tmp_path), "stars": 80}), encoding="utf-8")
    with pytest.raises(RuntimeError):
        github.run([], tmp_path, get=refuses)
    assert github.load(tmp_path)["stars"] == 80
    with pytest.raises(ValueError, match="which one"):
        github.run([], None, get=refuses)


@pytest.mark.parametrize(("request_", "skill"), [
    ("Haz un short sobre el repositorio de GitHub ollama/ollama que es tendencia", "vf-repo-short"), ("Recomiéndame 5 repositorios de GitHub para aprender a programar", "vf-repo-short"), ("un video de https://github.com/ana/cosa", "vf-repo-short"),
    ("short sobre proyectos en tendencia en GitHub", "vf-repo-short"), ("a short about a trending repo", "vf-repo-short"),
    ("un video narrado sobre el repositorio ana/cosa", ""), ("la polémica de un repositorio que borró todo", "vf-news-short"), ("un short de gatos y guárdalo en mi repositorio", ""), ("un short de gatos y haz commit al repo", ""), ("un video sobre qué es una GPU", "")])
def test_a_request_about_a_repository_calls_its_recipe(request_, skill):
    assert getattr(recipes.find(request_), "skill", "") == skill


def test_another_style_does_not_call_the_recipe():
    assert recipes.find("un short del repo ana/cosa", ["vecinos"]) is None and recipes.find("un short del repo ana/cosa", ["pixelbeat"])


def test_the_starter_is_a_film_that_works_and_asks_for_the_true_figures(tmp_path):
    d = new_project(tmp_path, "cosa", request="un short del repositorio ana/cosa")
    assert "- Recipe: vf-repo-short" in (d / "brief.md").read_text(encoding="utf-8")
    v = beats.load(d / "video.py")
    assert v.check() == [] and v.clock.duration == 32
    st = beats.status(d)
    assert f"repo ana/cosa --project {d}" in st.todo and "starter" in st.problems[0]
    with pytest.raises(ValueError, match="starter"):
        github.run([], d, get=web())
    github.run(["ana/cosa"], d, get=web())
    assert recipes.todo(d) == ""
    assert beats.load(d / "video.py").check() == []                                      # and it holds with those of another repository


def written(e):
    return ([e.text] if isinstance(e, Text) else []) + [x for c in getattr(e, "children", []) for x in written(c)]


def test_a_card_shows_only_what_is_known():
    page = github.fetch("ana/cosa", get=web())[0]
    assert written(repo_card("c", page, 0.0, says="Hace cosas", chips=[0, 0, 0])) == ["github.com/ana", "cosa", "Hace cosas", "12.9k", "Python", "MIT"]
    assert written(repo_card("c", github.form("ana/cosa"), 0.0, chips=[0, 0, 0])) == ["github.com/ana", "cosa"]
    assert written(repo_card("c", {**page, "license": ""}, 0.0, chips=[0, 0, 0]))[-1] == "sin licencia"


def test_a_figure_is_never_rounded_up():
    assert [short(n) for n in (999, 12999, 149999, 1_290_000)] == ["999", "12.9k", "149k", "1.2M"]


def test_a_counter_ends_in_the_true_figure_and_a_belt_needs_a_thing_after_each_machine():
    assert count_up("n", 12999, 0, 1).children[-1].text == "12 999" and len(count_up("z", 0, 0, 1).children) == 1
    with pytest.raises(ValueError, match="2 stages"):
        belt("b", [("GUION", 1.0)], [])


def test_what_is_asked_to_an_assistant_is_typed_too():
    assert "".join(written(terminal("t", ["> hola", "$ adios"], times=[0, 1]))) == ">hola$adios"
