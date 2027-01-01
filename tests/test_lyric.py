"""lyric: words that fill a box on the beat of a song, what goes with them, the beats of a song and a render by parts."""

import json
import subprocess

import pytest

from vectorframes import Composition, Ellipse, Rect, Scene, parts, rhythm
from vectorframes.composition import compile_hyperframes
from vectorframes.elastic import groove
from vectorframes.kinetic import backdrop, handheld, hits
from vectorframes.lyric import ARRIVALS, HOURS, SHAPES, doodles, flash, hours, split, word
from vectorframes.pathmath import bounds
from vectorframes.shaders import Shader, flat
from vectorframes.tools import find


def box(g, t, k=0):
    return bounds(g.children[k].d.at(t))


@pytest.mark.parametrize("shape", SHAPES)
@pytest.mark.parametrize("by", ARRIVALS)
def test_a_word_arrives_alive_and_settles_in_its_box(shape, by):
    g = word("w", "HOLA", 0.2, w=900, h=400, shape=shape, by=by)
    assert g.children[0].d.at(0.1) == "M0 0"
    assert g.children[0].opacity.value(0.2) == 1                                # on its frame, not on the next one
    x0, y0, x1, y1 = box(g, 1.9)
    assert 830 < x1 - x0 < 960 and -260 < y0 < -90 and 90 < y1 < 260
    assert by == "cut" or abs((box(g, 0.2)[3] - box(g, 0.2)[1]) - (y1 - y0)) > 40


def test_syllables_make_room_and_the_sung_one_has_a_colour():
    g = word("w", [(0, "HIE"), (0.5, "LO")], w=900, h=400, lit="#ffee22", fill="#ffffff")
    alone, pushed = box(g, 0.45), box(g, 1.5)
    assert pushed[2] - pushed[0] < 0.75 * (alone[2] - alone[0])
    assert box(g, 1.5, 1)[0] > pushed[2]
    assert (g.children[0].fill.at(0.3), g.children[0].fill.at(0.6)) == ("#ffee22", "#ffffff")
    assert [h.kind for h in g.sounds] == ["thump", "tick"]


def test_an_accent_goes_over_the_edge_and_does_not_shrink_its_letter():
    plain, accent = (box(word("w", s, w=300, h=400, by="cut", sway=0), 1) for s in ("E", "É"))
    assert accent[3] == pytest.approx(plain[3], abs=2) and accent[1] < plain[1] - 40


def test_it_jumps_on_the_beat_and_goes():
    g = word("w", "YA", 0, by="cut", sway=0, beats=[1.0], leave=2.0)
    tall = lambda t: box(g, t)[3] - box(g, t)[1]
    assert tall(1.0) > 1.1 * tall(0.9)
    assert tall(2.1) < 0.4 * tall(1.9) and g.children[0].opacity.value(2.2) == 0


def test_mistakes_are_told():
    for bad in ({"shape": "round"}, {"by": "fade"}):
        with pytest.raises(ValueError, match="use "):
            word("w", "A", **bad)
    with pytest.raises(ValueError, match="order"):
        word("w", [(1, "B"), (0, "A")])
    with pytest.raises(ValueError, match="epilepsy"):
        flash("f", 0, [], [("#fff", "#000")] * 4)
    with pytest.raises(ValueError, match="hour"):
        hours("h", [(0, "noon")])


def film(shutter=0.0, color="#ff0000"):
    ball = Ellipse("b", x=300, y=900, rx=80, fill=color)
    a = Scene("a", 0.5, "#111122", [backdrop("s", "squares"), backdrop("t", "torn"), backdrop("m", "beam"), word("w", "SI", 0), groove(ball, [0.2], x=300, y=980), flash("f", 0.1, [ball]), doodles("d", 3)])
    b = Scene("b", 0.5, "#223311", [hours("h", [(0, "day"), (0.2, "night")]), split("p", [Rect("l", x=200, y=500, w=90, h=90)], [Shader("r", [Rect("rr", x=800, y=500, w=90, h=90)], flat("#00ff00", rim="#ffffff"))])])
    return Composition(scenes=[handheld(a, kicks=[0.2]), b], shutter=shutter)


def test_everything_compiles_and_is_heard(tmp_path):
    comp = film()
    assert compile_hyperframes(comp, tmp_path).is_file()
    assert {"slam", "thump", "clack"} <= {h.kind for h in hits(comp)}
    assert set(HOURS) == {"dawn", "day", "dusk", "night"}


def test_the_hand_never_shows_the_edge():
    sc = handheld(Scene("a", 2, "#000000", [Rect("r", w=10, h=10)]), kicks=[0.5, 1], push=-0.2, sway=12)
    cam = sc.elements[0]
    for i in range(61):
        x, y, s = (getattr(cam, k).value(i / 30) for k in ("x", "y", "scale_x"))
        assert s >= 1 and x <= 0 and y <= 0 and x + 1080 * s >= 1079.9 and y + 1920 * s >= 1919.9


def test_groove_sinks_on_the_beat_and_keeps_its_feet():
    g = groove(Rect("r", x=540, y=1400, w=100, h=200), [1.0], x=540, y=1500)
    assert g.scale_y.value(1.0) < 0.95 < g.scale_y.value(0.5)
    assert (g.x, g.y) == (540, 1500)


def test_parts_paint_only_what_changed(tmp_path):
    ffmpeg = find("ffmpeg")
    if ffmpeg is None:
        pytest.skip("needs ffmpeg")
    painted = []

    def paint(folder):
        data = (folder / "index.html").read_text(encoding="utf-8")
        painted.append("torn" if "s0_t_0" in data else "other")
        n = json.loads(data.split("window.__VF = ")[1].split(";</script>")[0])["scenes"][0]["frames"] if "window.__VF = " in data else 15
        return subprocess.call([ffmpeg, "-v", "error", "-y", "-f", "lavfi", "-i", f"color=red:s=64x112:r=30:d={n / 30}", "-pix_fmt", "yuv420p", str(folder / "video.mp4")])

    parts.render(film(), tmp_path, paint, say=lambda s: None)
    assert len(painted) == 2
    parts.render(film(), tmp_path, paint, say=lambda s: None)
    assert len(painted) == 2
    out = parts.render(film(color="#00ff00"), tmp_path, paint, say=lambda s: None)
    assert len(painted) == 3 and out.is_file()
    with pytest.raises(ValueError, match="they are a, b"):
        parts.render(film(), tmp_path, paint, scenes=["c"])


def test_song_finds_its_beats(tmp_path):
    np = pytest.importorskip("numpy")
    ffmpeg = find("ffmpeg")
    if ffmpeg is None:
        pytest.skip("needs ffmpeg")
    sr, n = 22050, 22050 * 8
    x, noise = np.zeros(n), np.random.default_rng(1).normal(0, 0.5, 1500)
    for k in range(16):                                                         # 120 a minute, from 0.25 s
        i = int((0.25 + 0.5 * k) * sr)
        x[i:i + 1500] += (noise * np.exp(-np.arange(1500) / 300))[:n - i]
    raw = (np.clip(x, -1, 1) * 32000).astype("<i2").tobytes()
    subprocess.run([ffmpeg, "-v", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-", str(tmp_path / "s.wav")], input=raw, check=True)
    b = rhythm.beats(tmp_path / "s.wav")
    assert b.bpm == pytest.approx(120, abs=1)
    assert min(abs(t - 2.25) for t in b.beats) < 0.04
    assert min(abs(t - 2.25) for t, *_ in b.accents) < 0.04 and len(b.accents) < 24
