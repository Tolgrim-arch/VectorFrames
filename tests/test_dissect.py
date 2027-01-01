"""dissect: strikes, rests, cuts, loudness and the frames in order of any video."""

import subprocess

import pytest

pytest.importorskip("numpy")
from vectorframes import dissect
from vectorframes.tools import find

pytestmark = pytest.mark.skipif(find("ffmpeg") is None or find("ffprobe") is None, reason="needs ffmpeg and ffprobe")


@pytest.fixture(scope="module")
def clip(tmp_path_factory):
    """Two seconds of black, then two of white, with a tone in the first two and silence after."""
    path = tmp_path_factory.mktemp("dissect") / "clip.mp4"
    subprocess.run([find("ffmpeg"), "-v", "error", "-y",
                    "-f", "lavfi", "-i", "color=black:s=180x320:d=2", "-f", "lavfi", "-i", "color=white:s=180x320:d=2",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
                    "-filter_complex", "[0][1]concat=n=2:v=1:a=0[v];[2]apad=pad_dur=2[a]",
                    "-map", "[v]", "-map", "[a]", "-t", "4", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-c:a", "aac", str(path)], check=True)
    return path


def test_finds_the_strike_and_the_rest(clip):
    d = dissect.measure(clip)
    assert d.duration == pytest.approx(4, abs=0.1)
    assert d.strikes == d.cuts == [pytest.approx(2, abs=0.1)]
    assert d.rest == pytest.approx(2, abs=0.15) and d.alive < 0.05


def test_reads_the_sound_and_does_not_invent_effects_in_mono(clip):
    d = dissect.measure(clip)
    assert -60 < d.lufs < 0 and d.peak is not None
    assert d.heard is None


def test_sheets_hold_48_frames_each(clip, tmp_path):
    from PIL import Image

    (one,) = dissect.sheet(clip, tmp_path / "s.jpg", fps=2, width=60)
    assert Image.open(one).width == 12 * 64
    assert len(dissect.sheet(clip, tmp_path / "m.jpg", fps=15, width=60)) == 2
    (part,) = dissect.sheet(clip, tmp_path / "p.jpg", fps=15, start=1.8, end=2.2, width=60)
    assert part.is_file()


def test_the_command_compares_two(clip, tmp_path, capsys):
    from vectorframes.cli import main

    assert main(["dissect", str(clip), "--against", str(clip), "--sheet", str(tmp_path / "x.jpg")]) == 0
    out = capsys.readouterr().out
    assert "a strike every" in out and out.count(clip.name) >= 2
    with pytest.raises(FileNotFoundError):
        dissect.measure(tmp_path / "no.mp4")


def test_a_sheet_shows_what_is_seen_in_the_second_that_it_says(clip, tmp_path):
    from PIL import Image

    (one,) = dissect.sheet(clip, tmp_path / "late.jpg", fps=0.625, width=60)        # 0, 1.6 and 3.2 s: black, black, white
    im = Image.open(one).convert("L")
    assert [im.getpixel((30 + 64 * k, 60)) > 128 for k in range(3)] == [False, False, True]
