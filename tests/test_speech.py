"""What somebody says finds its place (speech.py)."""

import pytest

from vectorframes import Group, Rect, Text
from vectorframes.anchor import extent
from vectorframes.composition import Scene
from vectorframes.irasuto import Irasuto
from vectorframes.pulse import Clock, Pulse
from vectorframes.pulse.film import looped
from vectorframes.speech import _gap, head, lines, on_beat

someone = lambda id, x, size=1.3, **kw: Irasuto(id, x=x, y=1700, size=size, hair="short", **kw)


def meets(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


@pytest.mark.parametrize("x", [(250, 800), (330, 640), (200, 540)])
@pytest.mark.parametrize("size", [0.8, 1.5])
def test_a_balloon_is_over_who_speaks_and_on_no_face(x, size):
    a, b = someone("ana", x[0], size), someone("leo", x[1], size)
    said = [a.say("¿Y esto cuánto cuesta?", 0.2, 3, to=b), b.say("Es gratis", 0.5, 3, to=a)]
    els = [a.element(4), b.element(4), *said]
    Scene("s", 4, elements=els)
    boxes = [q.spot().box for q in said]
    assert not meets(*boxes)
    for box in boxes:
        assert box[0] >= 90 and box[1] >= 180 and box[2] <= 990
        assert not any(meets(box, (h[0] + 40, h[1] + 40, h[2] - 40, h[3] - 40)) for h in (head(els, "ana", 1), head(els, "leo", 1)))
    middle = lambda q: (q[0] + q[2]) / 2
    for box, own, other in ((boxes[0], "ana", "leo"), (boxes[1], "leo", "ana")):                   # it is nearer to who speaks, or over them
        own, other = head(els, own, 1), head(els, other, 1)
        assert _gap(box, own) < _gap(box, other) or abs(middle(box) - middle(own)) < 0.6 * abs(middle(box) - middle(other))
    assert a.speech and b.speech


def test_it_leaves_a_card_to_be_read():
    p = someone("ana", 540)
    card = p.present(Group("c", children=[Rect("r", 0, 0, 420, 260), Text("t", "GRATIS", 0, 0, 80)]), at=0.5)
    line = p.say("¡Y además es gratis!", 1, 4)
    Scene("s", 5, elements=[p.element(5), card, line])
    assert not meets(line.spot().box, extent(card, 3))


def test_the_tail_follows_who_walks():
    p = someone("ana", 100).walk(800, 0, 3)
    line = p.say("Llego tarde", 0.5, 3)
    Scene("s", 4, elements=[p.element(4), line])
    assert line.spot().tip(2.8)[0] - line.spot().tip(0.7)[0] > 200


def test_words_are_cut_in_lines_of_one_length():
    assert lines("Ni en broma") == "Ni en broma" and lines("a\nb c d e f g h i j k l m n") == "a\nb c d e f g h i j k l m n"
    assert lines("¿Me sube el sueldo?") == "¿Me sube\nel sueldo?" and lines("Pero si trabajo los sábados y los domingos").count("\n") == 2


def test_who_speaks_has_to_be_in_the_scene():
    p = someone("ana", 540)
    line = p.say("Hola", 0, 2)
    Scene("s", 3, elements=[someone("leo", 300).element(3), line])
    with pytest.raises(ValueError, match="There are: leo"):
        line.spot()


def video(who="leo"):
    v = Pulse(Clock(120, 4))
    shot = lambda at, d: [someone("leo", 540).element(d)]
    v.sign(0.5, 3.5, ["UN TITULAR", "LARGO"], bare=True)
    v.say(1, 3, "Lo digo yo", who)

    @v.scene(0, 4)
    def first(s):
        return looped(s, 12, shot)

    @v.scene(4, 12)
    def middle(s):
        return [someone("ana", 540).element(s.duration)]

    @v.scene(12, 16)
    def last(s):
        return looped(s, 12, shot)
    return v


def test_on_the_beat_with_the_name_alone_also_in_a_shot_that_loops():
    from vectorframes.pulse.film import headline

    v = video()
    spot = on_beat(v, v.signs[1])
    assert spot and spot.box[1] >= headline(v, 1, 3) - 1 > 300
    assert not [p for p in v.check() if "covers" in p or "safe area" in p]


def test_on_the_beat_a_wrong_name_is_said():
    v = video("leoo")
    with pytest.raises(ValueError, match=r"nobody is called 'leoo'.*leo"):
        v.check()


@pytest.mark.parametrize("style", ["classic", "papel", "nombre", "ficha", "juego"])
def test_in_a_narrow_gap_the_tail_is_short_and_the_cards_are_read(style):
    leo = someone("leo", 700, 1.0)
    top = head([leo.element(4)], "leo", 1)[1]
    cards = [Group(f"c{k}", x=230 + 310 * k, y=top - 420, children=[Rect(f"r{k}", 0, 0, 280, 300, fill="#ffffff"), Text(f"t{k}", ("LAVA", "SECA", "CUBRE")[k], 0, 110, 40)]) for k in range(3)]
    line = leo.say("Ve al médico\nya mismo", 0.2, 3, style=style)
    Scene("s", 4, elements=[*cards, leo.element(4), line])
    assert not any(meets(line.spot().box, extent(c, 1)) for c in cards)
