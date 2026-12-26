"""How a balloon looks (balloons.py)."""

import pytest

from vectorframes import Text
from vectorframes.balloons import LOOKS, STYLES, readable, tones
from vectorframes.callouts import balloon, balloon_size
from vectorframes.colour import lch
from vectorframes.composition import Scene
from vectorframes.irasuto import Irasuto
from vectorframes.irasuto_cast import saved
from vectorframes.layout import contrast
from vectorframes.pulse import Clock, Pulse
from vectorframes.pulse.film import signs

rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
words = lambda e: [x.text for x in e.iter() if isinstance(x, Text)]


@pytest.mark.parametrize("style", LOOKS)
@pytest.mark.parametrize("at", [(500, 900), (60, 400), (940, 420), (500, 40), (500, 410)])
def test_every_look_draws_its_words_with_the_tail_anywhere(style, at):
    b = balloon("b", "¿Qué año?\n¡Mil!", at, (500, 400), start=1, end=4, style=style)
    b.to_svg(2.5)
    said = "".join(words(b)).replace(" ", "").lower()
    assert said == "¿quéaño?¡mil!"
    assert b.prop("opacity", 0.9) == 0 and b.prop("opacity", 2.5) == 1 and b.prop("opacity", 4.01) == 0


@pytest.mark.parametrize("style", LOOKS)
def test_the_letters_fit_and_are_read_on_their_ground(style):
    look = LOOKS[style]
    small, large = balloon_size("Hola", style=style), balloon_size("Hola a todos\nlos de aquí", style=style)
    assert small[0] < large[0] and small[1] < large[1]
    assert contrast(rgb(look.ink), rgb(look.fill)) >= 4.5 or style == "color"


def test_all_the_words_are_there_long_before_it_leaves():
    for style in LOOKS:
        b = balloon("b", "Entonces renuncio\ny hago videos\ncon VectorFrames", (500, 900), start=0, end=3, style=style)
        assert all(x.prop("opacity", 1.4) > 0.99 for x in b.iter() if isinstance(x, Text))


def test_two_who_talk_never_have_the_same_colour():
    got = tones([("a", ["#5f6f95"]), ("b", ["#3a4252", "#b5382e"]), ("c", ["#5f6f95", "#888888"])])
    hues = [lch(c)[2] for c in got.values()]
    assert all(abs((p - q + 180) % 360 - 180) > 25 for i, p in enumerate(hues) for q in hues[i + 1:])
    assert all(contrast((255, 255, 255), rgb(c)) >= 4.5 for c in [*got.values(), readable("#ffe04a")])


def test_the_balloon_wears_the_colour_of_who_speaks():
    ana, leo = Irasuto("ana", x=300, y=1650, top="tee", top_color="#7fb77e"), Irasuto("leo", x=760, y=1650, top="tee", top_color="#e8808a")
    said = [p.say("Hola", 0, 2, style="color") for p in (ana, leo)]
    Scene("s", 3, elements=[ana.element(3), leo.element(3), *said])
    fills = [next(e.fill for e in q.iter() if e.id.endswith("_fb")) for q in said]
    assert [round(lch(c)[2] / 40) for c in fills] == [round(lch(c)[2] / 40) for c in ("#7fb77e", "#e8808a")]


def test_the_plate_has_the_name_that_was_asked_for():
    boss = saved("jefe", x=540, y=1650)
    for style in ("", "papel", "nombre", "juego", "ficha", "sobrio"):
        assert "Jefe" in words(boss.say("No", 0, 2, style=style))
        assert "Rosa" in words(boss.say("No", 0, 2, style=style, name="Rosa"))
        for id in ("p1", "boss"):
            assert words(Irasuto(id, x=540, y=1650).say("No", 0, 2, style=style)) == ["No"]


def test_a_name_longer_than_the_words_fits():
    for style in ("papel", "nombre", "ficha", "sobrio", "juego"):
        assert balloon_size("No", style=style, name="Inversiones del Sur")[0] > balloon_size("No", style=style)[0] + 100


def test_colours_of_its_own_choose_the_plain_one():
    assert any(e.fill == "#aabbcc" for e in balloon("b", "Hola", (0, 0), fill="#aabbcc").iter())


def test_the_name_is_said_once_for_a_video():
    v = Pulse(Clock(120, 4))
    v.called = {"boss": "La empresa"}
    v.say(1, 3, "Lo digo yo", "boss")

    @v.scene(0, 16)
    def only(s):
        return [saved("jefe", x=540, y=1700, size=1.3).element(s.duration)]

    assert "La empresa" in words(signs(v, v.clock.at(2))[0])


def test_a_wrong_style_lists_the_ones_there_are():
    with pytest.raises(ValueError, match="juego"):
        balloon("b", "Hola", (0, 0), style="nube")


@pytest.mark.parametrize("style", STYLES)
def test_on_the_beat_one_word_changes_them_all(style):
    v = Pulse(Clock(120, 4))
    v.balloons = style
    v.say(1, 3, "Lo digo yo", "boss")

    @v.scene(0, 16)
    def only(s):
        return [saved("jefe", x=540, y=1700, size=1.3).element(s.duration)]

    v.check()
    drawn = signs(v, v.clock.at(2))
    assert drawn and ("Jefe" in words(drawn[0])) == (style in ("juego", "papel", "nombre", "ficha", "sobrio"))


@pytest.mark.parametrize("style", STYLES)
def test_every_text_has_its_letters(style):
    b = balloon("b", "No", (500, 900), style=style, name="Laura")
    assert all(e.family for e in b.iter() if isinstance(e, Text))
