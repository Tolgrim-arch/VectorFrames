"""reportage: words on the seconds of a voice, things made of squares, figures in lights, a wall of scenes, and a filmed screen."""

import json
import subprocess
import sys
import types

import pytest

from vectorframes import Composition, Rect, Scene, catalog, dissect, kinetic_sound, tts
from vectorframes.align import Word
from vectorframes.kinetic import backdrop, hits, join
from vectorframes.pathmath import bounds
from vectorframes.reportage import (
    NOTHING,
    cue,
    dotted,
    fan,
    heard_words,
    hud,
    icons,
    night,
    peaks,
    pixels,
    recap,
    riffle,
    search,
    spoken,
    target,
    wires,
)
from vectorframes.tools import find

WORDS = [Word(w, a, a + 0.2) for w, a in (("Ya", 1.0), ("tenía", 1.2), ("veinte", 1.5), ("minutos", 1.9), ("y", 2.3), ("veinte", 2.6), ("años", 2.9))]
box = lambda i="b": Rect(i, w=200, h=200, fill="#ff0000")


def test_each_word_comes_on_its_second_and_the_line_makes_room():
    g = spoken("s", "ya tenía / *veinte=20* minutos", WORDS, 0.9, start=1.0, early=0, feel=None)
    assert [c.children[1].text for c in g.children] == ["ya", "tenía", "20", "minutos"]
    assert [round(h.at, 2) for h in g.sounds] == [0, 0.2, 0.5, 0.9]
    first = g.children[0]
    assert first.x.value(0.1) > first.x.value(0.8)     # alone it is in the middle; then it gives way
    assert g.children[2].children[1].fill != g.children[3].children[1].fill
    assert g.children[2].y.value(3) > first.y.value(3)


def test_a_phrase_is_looked_for_from_a_second_on_and_one_nobody_says_is_told():
    assert cue(WORDS, "¿Veinte?", 2) == [2.6]
    with pytest.raises(ValueError, match="nobody says"):
        cue(WORDS, "treinta", 0)
    wide = spoken("s", "ya tenía veinte minutos", WORDS, w=300)
    assert all(abs(c.x.value(9)) < 170 for c in wide.children)


def test_words_of_a_voice_or_of_a_project(tmp_path):
    rows = [{"text": "hola", "start": 1, "end": 1.2}]
    for data in (rows, {"words": rows}):
        (tmp_path / "w.json").write_text(json.dumps(data))
        assert heard_words(tmp_path / "w.json")[0].start == 1


def test_squares_assemble_it_and_take_it_apart():
    g = pixels("p", [box()], 0.5, dur=0.5, leave=2, box=(-100, -100, 100, 100), cell=20)
    shape = g.children[0].mask.d.at
    assert shape(0.4) == NOTHING and shape(1.2) == "M-100 -100H100V100H-100Z" and shape(2.6) == NOTHING
    assert 3 < shape(0.65).count("M") < 100
    assert g.children[1].d.at(1.5) == NOTHING and g.children[1].d.at(0.7) != NOTHING
    assert [h.kind for h in g.sounds] == ["data", "data"]


def test_the_figure_lands_on_its_value_inside_its_width():
    g = dotted("d", 15000000, 0.2, dur=0.5, w=800)
    d = g.children[0].mask.d.at
    assert d(0.1) == NOTHING and d(0.5) != d(2)
    x0, _, x1, _ = bounds(d(2))
    assert 600 < x1 - x0 <= 801
    assert [h.kind for h in g.sounds] == ["roll", "thump"]


def test_a_film_with_all_of_it_is_alive_and_every_sound_exists():
    a = Scene("a", 2, "#0c0820", [night("n"), hud("h", ["21 DIC"]), search("q", "un juego", 0.1, up=(1.2, 400)), peaks("pk", 0.2), target("t", 540, 900, 300, 300, 0.5, "QUIEN", side="left")])
    b = Scene("b", 2, "#ff1f35", [riffle("r", [backdrop("x1"), backdrop("x2")], 0), fan("f", [box("c1"), box("c2"), box("c3")], 0.3), icons("i", "M-20 0H20", waves=[0.5]), wires("w", 0, beats=[1])])
    c = Scene("c", 2, "#0c0820", [recap("z", [(a, 1.5), (b, 1.5)], 0, cols=2, rows=2, dim=(0.5, 0.6))])
    film = Composition(scenes=join([a, b, c], "pixels:540,700", "pixels"))
    assert film.frame_svg(1.0) != film.frame_svg(1.1)
    assert {h.kind for h in hits(film)} <= set(kinetic_sound.KINDS)
    with pytest.raises(ValueError, match="six pages"):
        riffle("r", [box(str(i)) for i in range(7)], 0)


@pytest.mark.parametrize("kind", ["key", "data", "riser", "shutter"])
def test_the_new_sounds_are_short_different_and_do_not_clip(kind):
    np = pytest.importorskip("numpy")
    make = kinetic_sound.KINDS[kind][0]
    one, two = make(seed=1), make(seed=2)
    assert 0.1 < np.abs(one[0]).max() < 0.7 and len(one[0]) == len(one[1])
    assert not np.array_equal(one[0], two[0])


@pytest.mark.skipif(not find("ffmpeg"), reason="needs ffmpeg")
def test_phrases_fall_on_their_seconds_and_what_does_not_fit_is_said(tmp_path, monkeypatch):
    def save(text, voice, rate, out):
        subprocess.run([find("ffmpeg"), "-v", "error", "-y", "-f", "lavfi", "-i", "sine=d=1.2", str(out)], check=True)
        return [(w, 0.1 + 0.5 * i, 0.5 + 0.5 * i) for i, w in enumerate(text.split())]
    monkeypatch.setattr(tts, "_save", save)
    (tmp_path / "l.txt").write_text("# nota\n0.5 | hola a\n1.0 | todos\n4 | ya\n")
    words, late = tts.guide(tmp_path / "l.txt", tmp_path / "v.wav")
    assert [w["start"] for w in words] == [0.5, 1.0, 1.46, 4.0] and len(late) == 1 and "todos" in late[0]
    assert heard_words(tmp_path / "v.json")[3].text == "ya" and not list(tmp_path.glob(".*"))
    (tmp_path / "l.txt").write_text("hola\n")
    with pytest.raises(ValueError, match="l.txt:1"):
        tts.guide(tmp_path / "l.txt", tmp_path / "v.wav")


def test_the_test_voice_gives_the_seconds_of_its_words(tmp_path, monkeypatch):
    class Communicate:
        def __init__(self, *a, **k):
            assert k["boundary"] == "WordBoundary"

        def stream_sync(self):
            yield {"type": "audio", "data": b"abc"}
            yield {"type": "WordBoundary", "offset": 10_000_000, "duration": 5_000_000, "text": "hola"}
    fake, wrong = types.ModuleType("edge_tts"), types.ModuleType("edge_tts.exceptions")
    fake.Communicate, wrong.EdgeTTSException = Communicate, RuntimeError
    http = types.ModuleType("aiohttp")
    http.ClientError = OSError
    for n, m in (("edge_tts", fake), ("edge_tts.exceptions", wrong), ("aiohttp", http)):
        monkeypatch.setitem(sys.modules, n, m)
    monkeypatch.delenv("SSL_CERT_FILE", raising=False)
    assert tts._save("hola", "v", "+0%", tmp_path / "a.mp3") == [("hola", 1.0, 1.5)]
    assert (tmp_path / "a.mp3").read_bytes() == b"abc"


@pytest.mark.skipif(not find("ffmpeg"), reason="needs ffmpeg")
def test_a_filmed_screen_is_straightened(tmp_path):
    src = tmp_path / "a.mp4"
    subprocess.run([find("ffmpeg"), "-v", "error", "-y", "-f", "lavfi", "-i", "color=black:s=320x480:d=0.3", "-vf", "drawbox=x=60:y=100:w=192:h=108:color=white:t=fill", "-pix_fmt", "yuv420p", str(src)], check=True)
    out = dissect.straighten(src, "60,100,252,100,252,208,60,208")
    raw = subprocess.run([find("ffmpeg"), "-v", "error", "-i", str(out), "-frames:v", "1", "-vf", "format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    assert len(raw) == 960 * 540 and sum(raw) / len(raw) > 220
    with pytest.raises(ValueError, match="eight numbers"):
        dissect.straighten(src, "1,2,3")


def test_it_is_found_by_what_people_say():
    assert "Edición Reportaje" in catalog.named_in("cuenta la polémica con la Edición Reportaje")
