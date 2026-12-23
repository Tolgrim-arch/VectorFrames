import array
import math
import wave
from itertools import pairwise

import pytest

from vectorframes.align import Word, align_script, match_to_script, to_srt
from vectorframes.captions import caption_elements, emphasis, find_phrase, pages
from vectorframes.text import phone_classes, syllables, tokenize_script
from vectorframes.tools import find

SCRIPT = "¿Tu marca necesita vídeos? [pausa] Hazlos con VectorFrames, hoy."


def test_tokenize_pauses_and_questions():
    w = tokenize_script(SCRIPT)
    assert [x.text for x in w][:3] == ["Tu", "marca", "necesita"]
    assert w[3].question and w[3].pause_after == 1.5
    assert w[-2].pause_after == 0.5 and w[-1].pause_after == 1.0


def test_syllables_and_phones():
    assert syllables("necesita") == 4 and syllables("acabó") == 3
    assert phone_classes("sigue")[0] == "F" and "V" in phone_classes("PNG")


def _synth(path, segs, sr=16000):
    """segments of (seconds, voiced?) -> vowel-like tone bursts separated by silence."""
    a = array.array("h")
    for dur, on in segs:
        for i in range(int(dur * sr)):
            a.append(int(9000 * math.sin(2 * math.pi * 180 * i / sr) * math.sin(math.pi * i / (dur * sr))) if on else 0)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sr)
        f.writeframes(a.tobytes())


def test_align_respects_pauses(tmp_path):
    p = tmp_path / "a.wav"
    _synth(p, [(0.2, False), (0.9, True), (0.5, False), (0.8, True), (0.3, False)])
    words = align_script(p, "uno dos tres. cuatro cinco")
    assert len(words) == 5 and all(b.start >= a.start for a, b in pairwise(words))
    assert 1.05 <= words[3].start <= 1.75  # 'cuatro' starts after the pause
    assert words[2].end <= 1.25


def test_match_to_script_interpolates():
    asr = [Word("tu", 0.0, 0.2), Word("marca", 0.2, 0.6), Word("videos", 1.2, 1.6), Word("vectorframes", 2.0, 2.8)]
    out = match_to_script(asr, SCRIPT)
    assert out[1].source == "asr" and out[2].source == "interpolated" and 0.6 <= out[2].start <= 1.2
    assert out[-1].start > out[-2].start


def test_captions_and_srt():
    words = [Word(t, i * 0.4, i * 0.4 + 0.35, pause_after=1.0 if t == "VectorFrames" else 0) for i, t in enumerate(["hazlos", "con", "VectorFrames", "hoy", "mismo"])]
    emph = emphasis(words)
    assert emph[2] and not emph[1]
    pg = pages(words, emph)
    assert [2] in pg
    els = caption_elements(words, "bold_pop")
    assert len(els) == len(pg)
    assert find_phrase(words, "hoy mismo")[0] == pytest.approx(1.2)
    assert to_srt(words, max_words=1).count("-->") == 5


@pytest.mark.skipif(not (find("ffmpeg") and find("ffprobe")), reason="ffmpeg missing")
def test_convert_roundtrip(tmp_path):
    from vectorframes.audio import convert, probe_duration

    src = tmp_path / "a.wav"
    _synth(src, [(0.5, True)])
    for ext in ("mp3", "ogg", "flac"):
        out = convert(src, tmp_path / f"a.{ext}")
        assert abs(probe_duration(out) - 0.5) < 0.1


def test_caption_extrabold_weight_and_word_spacing():
    import shutil

    from vectorframes.captions import _font_path, measure
    from vectorframes.elements import Group

    if shutil.which("fc-match"):
        p700 = _font_path("DejaVu Sans, sans-serif", 700)
        p800 = _font_path("DejaVu Sans, sans-serif", 800)
        assert p800 == p700 or (p800 and "Bold" in p800)
        assert measure("Dos", 52, 800, "DejaVu Sans, sans-serif") >= measure("Dos", 52, 700, "DejaVu Sans, sans-serif") * 0.99

    words = [Word("Dos", 0.0, 0.3), Word("metros", 0.3, 0.7), Word("de", 0.7, 0.9)]
    els = caption_elements(words, "clean", weight=800, size=52, family="DejaVu Sans, sans-serif", until=1.2)
    word_groups = [c for c in els[0].children if isinstance(c, Group)]
    assert len(word_groups) == 3
    for a, b in pairwise(word_groups):
        ta, tb = a.children[0], b.children[0]
        wa = measure(ta.text, ta.size, ta.weight, ta.family)
        wb = measure(tb.text, tb.size, tb.weight, tb.family)
        gap = (b.prop("x", 0.5) - wb / 2) - (a.prop("x", 0.5) + wa / 2)
        assert gap >= ta.size * 0.25

