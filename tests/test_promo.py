"""Advertisements (vf-promo): the request is understood, the pieces land where they say, and the strikes are heard over a song composed here."""

import math

import numpy as np
import pytest

from vectorframes import Composition, Scene, catalog, recipes
from vectorframes.cli import main
from vectorframes.crop import present
from vectorframes.kinetic import hits
from vectorframes.kinetic_sound import SR, lift
from vectorframes.lyric import Cuts
from vectorframes.promo import STACK, bites, burger, marquee, price, seal, tall
from vectorframes.pulse import Clock
from vectorframes.sound import Track

ASKED = ("Haz un video corto de un reel dinámico sobre una marca de hamburguesas ficticia. Usa música ficticia creada por VectorFrames o aprovechando e integrando las funcionalidades de mi repositorio AudioDirection. "
         "Haz que el vídeo sea sobre una oferta de descuento promocional de hamburguesa de carne con una bebida.")


def test_a_repository_that_helps_is_not_the_subject():
    assert recipes.find(ASKED) is None
    assert recipes.find("Haz un video sobre mi repositorio AudioDirection").skill == "vf-repo-short"
    assert "Anuncio de Producto" in catalog.named_in(ASKED) and "Edición Cinética" in catalog.named_in(ASKED)


def test_each_layer_lands_on_its_second():
    b = burger("b", 500, lands=[0.5 * k for k in range(1, 7)])
    top = b.children[-1]
    assert top.opacity.value(2.5) == 0 and top.y.value(2.9) < top.y.value(3.0) - 100
    assert top.y.value(9) == pytest.approx(-tall(500, STACK[:-1]), abs=1)
    assert [h.at for h in hits(Composition(scenes=[Scene("s", 4, elements=[b])]))] == [0.5, 1, 1.5, 2, 2.5, 3]
    with pytest.raises(ValueError, match="6 layers need 6 seconds"):
        burger("c", lands=[1])
    with pytest.raises(ValueError, match="no layer 'egg'"):
        burger("c", stack=("egg",))


def test_the_offer_strikes_three_times():
    s = Scene("s", 3, elements=[price("p", "$2", "$1", at=0.2, cut=1, now=2), seal("e", ["-50%", "HOY"], 2.5), marquee("m", "HOY", 300, at=0.1), bites("b", [(0.4, 500, 500, 90)], "#fff")])
    assert [(h.at, h.kind) for h in hits(Composition(scenes=[s])) if h.kind in ("pop", "clack", "slam", "thump")] == [(0.2, "pop"), (0.4, "clack"), (1, "clack"), (2, "slam"), (2.5, "thump")]
    with pytest.raises(ValueError, match="at < cut < now"):
        price("q", "$2", "$1", at=1, cut=0.5, now=2)


def test_cuts_on_a_clock_are_whole_frames():
    c = Cuts.on_clock(Clock(1800 / 14, 3), [0, 4, 12])
    assert c.long(0) * 30 == pytest.approx(56, abs=0.01) and len(c.on(1)) == 8


def test_a_strike_that_the_song_covers_is_raised():
    tone = lambda hz, n: np.sin(2 * math.pi * hz * np.arange(n) / SR)
    song = np.stack([0.5 * tone(700, SR)] * 2, 1)
    quiet, loud, lost = (Track(0.1 + 0.3 * k, (g * tone(900, 6000),) * 2) for k, g in enumerate((0.3, 0.9, 0.02)))
    raised, buried = lift(song, [quiet, loud, lost], [(0.1, "slam"), (0.4, "slam"), (0.7, "slam")])
    assert raised == 2 and quiet.gain > 1.5 and loud.gain == 1 and buried == [(0.7, "slam")]
    assert abs(song[round(0.72 * SR):round(0.74 * SR)]).max() < 0.3              # the song gives way there


def test_song_without_audio_says_what_to_do(tmp_path, capsys):
    f = tmp_path / "film.py"
    f.write_text("from vectorframes import Composition, Scene\ncomposition = Composition(scenes=[Scene('s', 1)])\n")
    assert main(["song", "--over", str(f)]) != 0 and "compose one" in capsys.readouterr().err
    assert main(["song"]) != 0


def test_what_is_hidden_is_not_painted():
    svg = '<svg><g id="a" opacity="0"><g id="b"><rect/></g></g><g id="c" opacity="0.5"/><g id="d" opacity="0"><path id="e"/></g><use href="#e"/></svg>'
    assert present(svg) == '<svg><g id="c" opacity="0.5"/><g id="d" opacity="0"><path id="e"/></g><use href="#e"/></svg>'
