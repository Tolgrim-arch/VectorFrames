"""The creator of characters: a sentence becomes a person, is kept, and comes back; the wardrobe, the caricature and who has no known face."""

import json

import pytest

from vectorframes import irasuto_cast as cast
from vectorframes import irasuto_creator as creator
from vectorframes import irasuto_wardrobe as wardrobe
from vectorframes import styles
from vectorframes.cli import main
from vectorframes.irasuto import Irasuto
from vectorframes.svgfile import illustration, svg_text


def ids(p, t=1):
    return [e.id for e in p.element(t).iter()]


@pytest.mark.parametrize("said, spec", [
    ("una doctora mayor, seria, con el pelo corto rosa y gafas rojas", {"woman": True, "age": "elder", "mood": "serious", "top": "coat", "hair": "pixie", "hair_color": creator.COLOURS["rosa"], "colors": {"glasses": creator.COLOURS["rojo"]}}),
    ("red haired woman with pink hoodie and blue cap", {"hair_color": creator.COLOURS["red"], "top": "hoodie", "top_color": creator.COLOURS["pink"], "extras": ("cap",), "colors": {"cap": creator.COLOURS["blue"]}}),
    ("hombre con polera blanca a rayas rojas y zapatillas negras", {"woman": False, "top_color": "#ffffff", "pattern": "stripes", "pattern_color": creator.COLOURS["rojo"], "shoes": "sneakers", "shoe_color": creator.COLOURS["negro"]}),
    ("un niño con gorra roja y sin pecas", {"age": "child", "marks": (), "extras": ("cap",)}),
    ("mujer de ojos verdes", {"eyes": "iris", "eye_color": creator.COLOURS["verde"]}),
    ("hombre de pelo largo despeinado, mandíbula ancha y nariz enorme", {"hair": "long", "dome": "messy", "exaggerate": {"jaw": 1.12, "nose": 1.35}}),
    ("un cocinero con gorra de policía", {"top": "chef", "extras": ("moustache", "scarf", "police_cap")}),
])
def test_a_sentence_is_understood(said, spec):
    got = creator.describe(said)
    assert not got.unknown and {k: got.spec.get(k) for k in spec} == spec


def test_the_same_words_give_the_same_person_and_another_take_gives_another():
    a, b, c = (creator.describe("una mujer con vestido verde", k).spec for k in (1, 1, 2))
    assert a == b != c and a["top_color"] == c["top_color"]
    assert creator.describe("una mujer cuántica").unknown == ["cuantica"]


@pytest.mark.parametrize("name", list(cast.OTHER_HALF))
def test_every_trade_has_its_other_half(name):
    who, woman = cast.saved(name), cast.OTHER_HALF[name][1]
    assert who.woman is woman and not (woman and {"beard", "moustache"} & set(who.extras))
    assert cast.saved(name, "other").head_shape == who.head_shape              # it does not depend on the id


def test_no_name_means_two_people():
    others, names = {styles.words(n) for n in cast.OTHER_HALF}, [styles.words(a) for v in cast.ALIASES.values() for a in v]
    assert len(names) == len(set(names)) and not others & {*names, *cast.ROLES, *cast.SAVED}


def test_a_character_is_kept_and_returns(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cast, "HOME", tmp_path / "characters")
    monkeypatch.setattr(creator, "HOME", tmp_path / "characters")
    assert main(["character", "una bombera alegre", "--set", "exaggerate.chin=1.2", "--save", "Vera Luz", "-o", str(tmp_path / "v.png")]) == 0
    assert json.loads((tmp_path / "characters" / "vera-luz.json").read_text(encoding="utf-8"))["name"] == "Vera Luz"
    vera = cast.saved("vera luz", x=300)
    assert vera.called == "Vera luz" and vera.more == {"chin": 1.2} and isinstance(vera.extras, tuple)
    assert "vest" not in creator.describe("Vera Luz sin chaleco").spec["extras"]
    with pytest.raises(ValueError, match="already somebody"):
        creator.keep("jefe", {})
    assert main(["character", "jefe", "--set", "hat=red"]) == 2 and "hat" in capsys.readouterr().err


def test_who_has_no_known_face_is_blue_and_has_none():
    spec = creator.describe("un programador desconocido").spec
    p = Irasuto("p", **spec).feel("happy").talk(0.2, 0.8)
    assert "p_what" in ids(p) and not [i for i in ids(p) if "_e0" in i or "_m_" in i or "_ck" in i]
    assert spec["emblem"] == "code" and "beard" not in spec["extras"]
    from vectorframes import colour
    from vectorframes.irasuto_props import cup

    held = Irasuto("q", unknown=True).hold(cup("c", 90, "#ff0000")).element(1)
    fills = {e.id: e.fill for e in held.iter() if isinstance(getattr(e, "fill", None), str) and e.fill.startswith("#")}
    assert "#ff0000" in fills.values()                                         # what they hold keeps its colour
    assert all(colour.lch(c[:7])[1] < 0.06 for i, c in fills.items() if i.startswith("q"))
    assert cast.saved("desconocido").unknown and not cast.saved("empleado").unknown


@pytest.mark.parametrize("view", ["front", "left", "profile_right", "back"])
def test_the_whole_wardrobe_is_drawn_from_every_side(view):
    for extra in wardrobe.MORE:
        assert "nan" not in svg_text(illustration(Irasuto("p", extras=(extra,), facing=view).element(1)), 0.5)
    for top in ("scrubs", "uniform", "chef", "robe", "tank", "dress"):
        for figure in ("classic", "heavy"):
            svg_text(illustration(Irasuto("p", top=top, figure=figure, pattern="checks", emblem="LIVE", shoes="boots", facing=view, drawn=({"d": "M0 0L9 9L0 9Z", "fill": "#123456"},)).element(1)), 0.5)


def test_what_is_written_on_the_chest_can_be_read_from_the_left():
    word = lambda side: next(e for e in Irasuto("p", emblem="LIVE", facing=side).element(1).iter() if e.id.endswith("_emb_g"))
    assert word("left").scale_x == -1                                          # inside a mirror
    with pytest.raises(ValueError, match="6 letters"):
        Irasuto("p", emblem="DEMASIADO")


def test_a_trait_taken_further_changes_the_head_and_nothing_else():
    a, b = Irasuto("p"), Irasuto("p", exaggerate={"jaw": 1.3, "eyes": 1.2})
    assert b.head_shape.w[4] == pytest.approx(1.3 * a.head_shape.w[4]) and b.head_shape.w[:4] == a.head_shape.w[:4]
    assert next(e for e in b.element(1).iter() if e.id == "p_face_e0").scale_x == 1.2
    with pytest.raises(ValueError, match="jaw"):
        Irasuto("p", exaggerate={"ears": 2})


def test_two_who_look_alike_are_told():
    who = [(n, creator.describe(n).spec) for n in ("jefe", "doctora", "niño")]
    assert creator.alike(who) == [] and "share" in creator.alike([who[0], ("copy", who[0][1])])[0]


def test_the_people_of_a_video_are_of_irasutoya_unless_another_style_is_named(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert styles.people_of([]) == styles.people_of(["pixelbeat"]) == "vector-irasutoya" and styles.people_of(["vecinos"]) == "vecinos"
    assert main(["new", "uno", "--request", "un video sobre un repositorio"]) == 0
    assert "- Characters: vector-irasutoya" in (tmp_path / "projects" / "uno" / "brief.md").read_text(encoding="utf-8")
    assert main(["styles"]) == 0 and capsys.readouterr().out.rindex("\nvecinos") > 0


def test_a_trade_does_not_lend_its_beard_to_a_head_that_is_told():
    told = creator.describe("programador de pelo azul largo y sudadera negra con rayo")
    assert "beard" not in told.spec["extras"] and told.spec["emblem"] == "bolt" and not told.unknown
    assert "beard" in creator.describe("programador").spec["extras"] and "beard" in creator.describe("programador de pelo azul con barba").spec["extras"]
