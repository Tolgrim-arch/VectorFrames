"""ffmpeg/ffprobe lookup, the pinned ffprobe download and the edge-tts test voice."""

import io
import subprocess
import sys
import tarfile
from argparse import Namespace

import pytest

from vectorframes import Composition, cli, tools, tts
from vectorframes.cli import main
from vectorframes.project import find_voice, new_project


@pytest.fixture
def bare(tmp_path, monkeypatch):
    """A machine with no system ffmpeg and an empty tools folder."""
    monkeypatch.setattr(tools.shutil, "which", lambda name: None)
    monkeypatch.setenv("VECTORFRAMES_TOOLS", str(tmp_path / "tools"))
    monkeypatch.setattr(tools, "platform_key", lambda: "linux-x64")
    return tmp_path


def serve(monkeypatch, content=b"probe"):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        info = tarfile.TarInfo("package/ffprobe" + (".exe" if sys.platform == "win32" else ""))
        info.size = len(content)
        tf.addfile(info, io.BytesIO(content))
    monkeypatch.setattr(tools.urllib.request, "urlopen", lambda url, timeout: io.BytesIO(buf.getvalue()))
    return buf.getvalue()


def test_missing_tool_points_to_setup(bare):
    assert tools.find("ffprobe") is None
    with pytest.raises(RuntimeError, match="vectorframes setup"):
        tools.require("ffprobe")


def test_ffprobe_is_checked_then_found(bare, monkeypatch):
    import base64
    import hashlib

    data = serve(monkeypatch)
    with pytest.raises(RuntimeError, match="SHA-512"):
        tools.install_ffprobe()
    assert tools.find("ffprobe") is None
    monkeypatch.setitem(tools.FFPROBE, "linux-x64", ("5.2.0", base64.b64encode(hashlib.sha512(data).digest()).decode()))
    installed = tools.install_ffprobe()
    assert tools.find("ffprobe") == str(installed)


def test_ffmpeg_falls_back_to_the_wheel(bare):
    imageio_ffmpeg = pytest.importorskip("imageio_ffmpeg")
    assert tools.find("ffmpeg") == imageio_ffmpeg.get_ffmpeg_exe()


def test_hyperframes_gets_the_same_binaries(tmp_path, monkeypatch):
    seen = {}
    monkeypatch.setattr(cli.shutil, "which", lambda name: name)
    monkeypatch.setattr(cli, "find", lambda name: f"/x/{name}")
    monkeypatch.setattr(cli.subprocess, "call", lambda cmd, cwd, env: seen.update(env) or 0)
    monkeypatch.delenv("HYPERFRAMES_FFPROBE_PATH", raising=False)
    cli._npx(["lint"], tmp_path)
    assert seen["HYPERFRAMES_FFPROBE_PATH"] == "/x/ffprobe"


@pytest.fixture
def proj(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    d = new_project("projects", "bread", language="es")
    (d / "audio").mkdir(exist_ok=True)
    (d / "script.md").write_text("## Narration\nHola. [pausa breve] Esto es pan.\n## Causal chain\nno\n", encoding="utf-8")
    return d


def test_voice_speaks_only_the_narration(proj, monkeypatch):
    seen = []
    monkeypatch.setattr(tts, "_save", lambda text, voice, rate, out: seen.append((text, voice, rate)) or out.write_bytes(b"mp3"))
    monkeypatch.setattr(tts, "_join", lambda parts, out: out.write_bytes(b"mp3"))
    (proj / "words.json").write_text("{}", encoding="utf-8")
    assert main(["voice", "bread", "--test", "--rate=-10%"]) == 0
    assert seen == [("Hola.", "es-MX-DaliaNeural", "-10%"), ("Esto es pan.", "es-MX-DaliaNeural", "-10%")]
    assert not (proj / "words.json").exists()
    assert [p.name for p in (proj / "audio").glob("*.mp3")] == [tts.FILE]
    assert main(["voice", "bread", "--test"]) == 0  # it may replace its own file


def test_the_pauses_of_the_script_are_silences_of_the_test_voice(tmp_path):
    md = "## Narration\nUno [ríe] dos. [pausa]\n\nTres. [pausa breve] Cuatro. [pausa]\n\n## Voice direction\nNada."
    assert tts.spoken_parts(md) == [("Uno dos.", 0.7), ("Tres.", 0.35), ("Cuatro.", 0.7)]
    ffmpeg = tools.require("ffmpeg")
    parts = []
    for n in range(2):  # half a second of voice between two silences, as the service delivers it
        f = tmp_path / f"{n}.mp3"
        subprocess.run([ffmpeg, "-v", "error", "-f", "lavfi", "-i", "sine=300:d=0.5", "-af", "adelay=200,apad=pad_dur=0.9", str(f)], check=True)
        parts.append((f, 0.7 * (1 - n)))
    tts._join(parts, tmp_path / "out.mp3")
    probe = subprocess.run([tools.require("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(tmp_path / "out.mp3")], capture_output=True, text=True, check=True)
    assert float(probe.stdout) == pytest.approx(1.85, abs=0.2)


def test_voice_never_replaces_a_recording(proj, monkeypatch, capsys):
    monkeypatch.setattr(tts, "_save", lambda *a: pytest.fail("must not synthesize"))
    (proj / "audio" / "mine.wav").write_bytes(b"x")
    assert main(["voice", "bread", "--test"]) == 2
    assert "mine.wav" in capsys.readouterr().err


def test_the_test_voice_is_never_final(proj):
    (proj / "audio" / tts.FILE).write_bytes(b"x")
    (proj / "intake.json").write_text(f'{{"audio": "audio/{tts.FILE}"}}', encoding="utf-8")
    (proj / "words.json").write_text("{}", encoding="utf-8")

    def blockers(quality):
        a = Namespace(quality=quality, allow_placeholders=False)
        return cli._render_blockers(proj, Composition(scenes=[]), a)

    assert "not allowed in a final video" in blockers("standard")[0] and blockers("draft") == []
    (proj / "audio" / "mine.wav").write_bytes(b"x")  # the recording arrives: it wins, and has to be timed
    assert find_voice(proj).name == "mine.wav"
    assert "run `intake" in blockers("standard")[0]


def test_the_command_goes_on_inside_the_venv_that_setup_made(tmp_path, monkeypatch):
    from vectorframes.__main__ import venv_python

    monkeypatch.delenv("VECTORFRAMES_NO_VENV", raising=False)
    monkeypatch.setattr(sys, "prefix", sys.base_prefix)
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(sys, "argv", ["vectorframes", "status"])
    assert venv_python(tmp_path) is None  # nothing installed yet: `doctor` has to work before `setup`
    exe = tmp_path / ".venv/bin/python"
    exe.parent.mkdir(parents=True)
    exe.touch()
    assert venv_python(tmp_path) is None  # an environment left half made
    (tmp_path / ".venv/lib/python3.12/site-packages/vectorframes-0.1.dist-info").mkdir(parents=True)
    assert venv_python(tmp_path) == exe
    monkeypatch.setattr(sys, "argv", ["vectorframes", "setup"])
    assert venv_python(tmp_path) is None
