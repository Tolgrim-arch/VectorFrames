import subprocess
import wave

import pytest

from vectorframes import export, tools
from vectorframes.pulse.clock import Clock
from vectorframes.pulse.video import Pulse

pytestmark = pytest.mark.skipif(tools.find("ffmpeg") is None, reason="needs ffmpeg")


def test_the_bitrate_fits_the_limit_with_its_audio():
    kbps = export.video_kbps(30, 7)
    total_mb = (kbps + export.AUDIO_KBPS) * 30 / 8 / 1000
    assert total_mb <= 7 * 0.98
    assert export.video_kbps(3600, 0.1) == 100   # a floor, so that it always makes a picture


def test_a_copy_is_written_under_its_limit(tmp_path):
    src, dst = tmp_path / "src.mp4", tmp_path / "copy.mp4"
    subprocess.run([tools.require("ffmpeg"), "-v", "error", "-f", "lavfi", "-i", "testsrc=size=360x640:rate=30", "-t", "3",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=3", "-c:v", "libx264", "-c:a", "aac", "-shortest", str(src)], check=True)
    size = export.make(src, dst, 0.2)
    assert 0 < size <= 0.2 * 1e6
    assert abs(export.duration(dst) - 3) < 0.3


def test_a_draft_renders_half_the_frames_at_a_quarter_of_the_work(tmp_path):
    wav = tmp_path / "silence.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(44100), w.writeframes(b"\0" * 44100 * 2 * 2 * 2)
    ck = Clock(120, 2)                                   # 4 s at 30 frames per second
    v = Pulse(ck, None)
    v.draw(lambda c, t: c.sky(("#101030", "#202050")))
    out = v.render(tmp_path / "draft.mp4", audio=wav, draft=True)
    probe = subprocess.run([tools.require("ffprobe"), "-v", "error", "-select_streams", "v:0", "-count_frames",
                            "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames", "-of", "csv=p=0", str(out)],
                           capture_output=True, text=True, check=True).stdout.strip()
    assert probe.split(",")[:3] == ["1080", "1920", "15/1"]
    assert int(probe.split(",")[3]) == 60


def test_a_heavy_video_says_how_to_make_its_light_copy(tmp_path, capsys):
    from vectorframes import Composition
    from vectorframes.cli import verify_video

    heavy, light = tmp_path / "heavy.mp4", tmp_path / "light.mp4"
    heavy.write_bytes(bytes(8_000_000))
    light.write_bytes(bytes(1000))
    verify_video(light, Composition())
    assert "export" not in capsys.readouterr().out
    verify_video(heavy, Composition())
    assert f"export {heavy}" in capsys.readouterr().out
