"""The path of an agent without context: clear errors, `doctor`, `status` and the guards before a render."""

import argparse
import math
import re
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path

import pytest
from test_gates import consult, fill

from vectorframes import cli, gates
from vectorframes.align import estimate_words, save_words
from vectorframes.cli import main
from vectorframes.guide import Check, status
from vectorframes.project import animatic, find_voice, narration_text, new_project, project_language, stamp, voice_files
from vectorframes.tools import find

ROOT = Path(__file__).resolve().parent.parent


def tone(path, seconds=1.0):
    n = int(16000 * seconds)
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, 16000, 0, "NONE", ""))
        w.writeframes(struct.pack(f"<{n}h", *(int(8000 * math.sin(i / 10)) for i in range(n))))
    return path


@pytest.fixture
def proj(tmp_path, monkeypatch):
    """The good evaluation case, in a folder where it can be called by name."""
    monkeypatch.chdir(tmp_path)
    return Path(shutil.copytree(ROOT / "evaluations" / "cases" / "sky-good", "projects/sky"))


def record(d):
    (d / "audio").mkdir(exist_ok=True)
    tone(d / "audio" / "voice.wav")
    save_words(estimate_words(narration_text((d / "script.md").read_text(encoding="utf-8"))), d / "words.json")


def undraw(d, scene="arriba"):
    f = d / "video.py"
    f.write_text(f.read_text(encoding="utf-8").replace(f'@board.scene("{scene}")\n', ""), encoding="utf-8")


@pytest.mark.parametrize("argv,hint", [
    (["check", "nope"], "projects here: sky"),
    (["render", "nope"], "vectorframes new"),
    (["preview", "nope.py"], "not found"),
    (["intake", "sky"], "ask the user for the recording"),
    (["new", "Bad Name"], "lowercase"),
    (["new", "sky"], "already exists"),
    (["sfx", "render", "nope"], "sfx list"),
    (["models", "install", "nope"], "small"),
])
def test_expected_problems_say_what_to_do(proj, capsys, argv, hint):
    assert main(argv) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: ") and hint in err and "Traceback" not in err


def test_bug_in_video_script_keeps_its_traceback(proj, capsys):
    (proj / "video.py").write_text("x = {}\nx['missing']\n", encoding="utf-8")
    assert main(["build", "sky"]) == 2
    err = capsys.readouterr().err
    assert "Traceback" in err and "line 2" in err and "KeyError" in err


def test_scaffold_builds_before_the_voice_exists(proj):
    undraw(proj)
    assert main(["build", "sky"]) == 0
    html = (proj / "build" / "index.html").read_text(encoding="utf-8")
    assert "arriba: not drawn yet" in html and "<audio" not in html


def test_stray_files_are_not_the_voice(proj):
    (proj / "audio").mkdir()
    for n in (".gitkeep", ".DS_Store", "._voice.wav", "notes.txt"):
        (proj / "audio" / n).touch()
    assert voice_files(proj) == []
    tone(proj / "audio" / "voice.wav")
    assert find_voice(proj).name == "voice.wav"


def test_several_recordings_use_the_one_intake_measured(proj):
    (proj / "audio").mkdir()
    for n in ("a.wav", "b.wav"):
        tone(proj / "audio" / n)
    with pytest.raises(RuntimeError, match="--audio"):
        find_voice(proj)
    (proj / "intake.json").write_text('{"audio": "C:\\\\rec\\\\b.wav"}', encoding="utf-8")
    assert find_voice(proj).name == "b.wav"


@pytest.mark.skipif(not (find("ffmpeg") and find("ffprobe")), reason="needs ffmpeg")
def test_intake_keeps_an_outside_recording_and_uses_the_brief_language(proj, tmp_path, monkeypatch):
    from vectorframes import align

    brief = proj / "brief.md"
    brief.write_text(brief.read_text(encoding="utf-8").replace("Language: es", "Language: en"), encoding="utf-8")
    seen = {}
    real = align.transcribe
    monkeypatch.setattr(align, "transcribe", lambda *a, **k: seen.update(k) or real(*a, **{**k, "backend": "align"}))
    assert main(["intake", "sky", "--audio", str(tone(tmp_path / "take1.wav", 12))]) == 0
    assert find_voice(proj) == proj / "audio" / "take1.wav"
    assert seen["language"] == project_language(proj) == "en"
    (proj / "audio" / "take1.wav").write_bytes(b"another take")
    assert main(["intake", "sky", "--audio", str(tmp_path / "take1.wav")]) == 2


def test_render_needs_reviews_voice_and_artwork(proj, monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(cli, "_npx", lambda args, cwd: calls.append(args) or 0)
    monkeypatch.setattr(cli, "verify_video", lambda path, comp: [])
    assert main(["render", "sky"]) == 1
    assert "reviews not passed: script: none" in capsys.readouterr().err
    monkeypatch.setattr(gates, "gate", lambda d, name: gates.Gate(name, "passed"))
    assert main(["render", "sky"]) == 1
    assert "not timed" in capsys.readouterr().err
    record(proj)
    undraw(proj)
    assert main(["render", "sky"]) == 1
    assert "without artwork: arriba" in capsys.readouterr().err and calls == []
    assert main(["render", "sky", "--quality", "draft"]) == 0
    shutil.copy(ROOT / "evaluations" / "cases" / "sky-good" / "video.py", proj)
    assert main(["render", "sky"]) == 0
    assert "mix.m4a is missing" in capsys.readouterr().err
    assert len(calls) == 2 and "--quiet" in calls[-1]
    assert "rendered, quality standard" in (proj / "production.md").read_text(encoding="utf-8")


def test_a_voice_sent_compressed_is_unpacked(proj, tmp_path):
    import zipfile

    from vectorframes.project import unpack_voice

    wav = tone(tmp_path / "voz.wav")
    with zipfile.ZipFile(tmp_path / "voz.zip", "w") as z:
        z.write(wav, "../../carpeta/voz.wav")
        z.writestr("leeme.txt", "hola")
    out = unpack_voice(tmp_path / "voz.zip", proj / "audio")
    assert out == proj / "audio" / "voz.wav" and out.read_bytes() == wav.read_bytes()
    with zipfile.ZipFile(tmp_path / "dos.zip", "w") as z:
        z.writestr("a.wav", b"1")
        z.writestr("b.wav", b"2")
    with pytest.raises(RuntimeError, match="2 recordings"):
        unpack_voice(tmp_path / "dos.zip", proj / "audio")


def test_failed_render_leaves_no_old_video(proj, monkeypatch):
    record(proj)
    (proj / "build").mkdir()
    (proj / "build" / "video.mp4").write_bytes(b"old")
    monkeypatch.setattr(cli, "_npx", lambda args, cwd: 7)
    assert main(["render", "sky", "--skip-story-check"]) == 7
    assert not (proj / "build" / "video.mp4").exists()


@pytest.mark.skipif(not (find("ffmpeg") and find("ffprobe")), reason="needs ffmpeg")
def test_verify_video_measures_the_file(tmp_path):
    mp4 = tmp_path / "v.mp4"
    subprocess.run([find("ffmpeg"), "-v", "error", "-f", "lavfi", "-i", "color=s=64x112:d=1:r=30", str(mp4)], check=True)
    comp = argparse.Namespace(width=64, height=112, duration=1.0, audio=None)
    assert cli.verify_video(mp4, comp) == []
    comp.audio, comp.duration, comp.width = "x", 5.0, 1080
    assert len(cli.verify_video(mp4, comp)) == 3


def test_status_walks_every_stage(proj, capsys):
    blank = new_project("projects", "blank")
    assert status(blank).stage == "research" and "read vf-research" in status(blank).read[0]
    consult(proj)
    (proj / "review").mkdir()
    fill(gates.critique(proj, "script"))
    (proj / "audio").mkdir()
    tone(proj / "audio" / "voice.wav")
    assert "vectorframes intake" in status(proj).todo
    record(proj)
    assert status(proj).stage.startswith("review of plan")
    fill(gates.critique(proj, "plan"), quotes=[b.get(k)[:60].rsplit(" ", 1)[0] for b in animatic(proj)[0].beats for k in ("picture", "happens", "says")])
    assert status(proj).stage == "styleframes"
    stamp(proj, "look")
    assert status(proj).stage == "review of look: not reviewed yet"
    real = gates.gate
    passed = {"script", "plan", "look"}
    gates.gate = lambda d, name: gates.Gate(name, "passed") if name in passed else real(d, name)
    try:
        undraw(proj)
        assert status(proj).stage == "storyboard drawings" and "arriba" in status(proj).problems[0]
        shutil.copy(ROOT / "evaluations" / "cases" / "sky-good" / "video.py", proj)
        stamp(proj, "boards")
        assert status(proj).stage.startswith("review of storyboard")
        passed.add("storyboard")
        music = (proj / "storyboard.md").read_text(encoding="utf-8")
        (proj / "storyboard.md").write_text(music.replace("- Mood: wonder", ""), encoding="utf-8")
        assert status(proj).stage == "music" and "music set" in status(proj).todo
        (proj / "storyboard.md").write_text(music, encoding="utf-8")
        assert status(proj).stage == "sound"
        (proj / "mix.m4a").touch()
        assert status(proj).stage == "scene images"
        stamp(proj, "scenes")
        assert status(proj).stage.startswith("review of final")
        passed.add("final")
        assert status(proj).stage == "render"
        (proj / "build").mkdir()
        (proj / "build" / "video.mp4").touch()
        assert status(proj).stage == "delivery"
        f = proj / "storyboard.md"
        f.write_text(f.read_text(encoding="utf-8").replace("- Says: The whole sky", "- Note: The whole sky"), encoding="utf-8")
        assert status(proj).stage == "storyboard, written"
        f = proj / "script.md"
        f.write_text(f.read_text(encoding="utf-8").replace("te falta.", "te falta hoy."), encoding="utf-8")
        assert status(proj).stage == "intake" and status(proj).problems
    finally:
        gates.gate = real
    capsys.readouterr()
    assert main(["status"]) == 0
    out = capsys.readouterr().out
    assert "blank" in out and "sky" in out


def test_a_request_for_a_script_ends_with_the_script(proj, capsys, monkeypatch):
    """Someone who asks only for a script is not sent on to draw a video, nor shown errors about art they did not ask for."""
    assert "- Deliver: script" in (new_project("projects", "words", deliver="script") / "brief.md").read_text(encoding="utf-8")
    brief = proj / "brief.md"
    brief.write_text(brief.read_text(encoding="utf-8") + "\n- Deliver: script\n", encoding="utf-8")
    consult(proj)
    assert status(proj).stage.startswith("review of script")
    monkeypatch.setattr(gates, "gate", lambda d, name: gates.Gate(name, "passed"))
    assert status(proj).stage == "delivery" and "script.md" in status(proj).todo
    (proj / "art.md").write_text("# Art\n", encoding="utf-8")
    capsys.readouterr()
    assert main(["check", str(proj)]) == 0 and "art.md" not in capsys.readouterr().out
    brief.write_text(brief.read_text(encoding="utf-8").replace("Deliver: script", "Deliver: poem"), encoding="utf-8")
    assert status(proj).stage == "brief" and "poem" in status(proj).problems[0]


def test_every_skill_status_names_exists(proj):
    names = set(re.findall(r'"(vf-[a-z-]+)"', (ROOT / "vectorframes" / "guide.py").read_text(encoding="utf-8")))
    assert names and all((ROOT / ".claude" / "skills" / n / "SKILL.md").is_file() for n in names)


def test_doctor_reports_fix_and_exit_code(monkeypatch, capsys):
    from vectorframes import guide

    monkeypatch.setattr(guide, "doctor", lambda: [Check("tool", False, "work", "install tool")])
    assert main(["doctor"]) == 1
    assert "fix: install tool" in capsys.readouterr().out
    monkeypatch.setattr(guide, "doctor", lambda: [Check("extra", False, "speed", "x", required=False)])
    assert main(["doctor"]) == 0


def test_doctor_and_status_run_without_site_packages(tmp_path):
    for cmd in ("doctor", "status"):
        r = subprocess.run([sys.executable, "-S", "-m", "vectorframes", cmd], cwd=ROOT, capture_output=True, text=True, check=False)
        assert "Traceback" not in r.stderr and r.stdout


def test_a_project_that_does_not_run_says_so_and_does_not_hide_the_others():
    r = subprocess.run([sys.executable, "-S", "-m", "vectorframes", "status"], cwd=ROOT, capture_output=True, text=True, check=False)
    assert r.returncode == 0 and "disco-duro" in r.stdout and "motosierra" in r.stdout
    assert "Traceback" not in r.stderr


def test_status_guides_styles_tools_and_motion_fx(proj, monkeypatch):
    from vectorframes import skills

    monkeypatch.setattr(gates, "gate", lambda d, name: gates.Gate(name, "passed"))
    (proj / "art.md").write_text("# Art\n", encoding="utf-8")
    record(proj)
    st_art = status(proj)
    assert st_art.stage == "art direction, written" and "styles" in st_art.todo and "tools" in st_art.todo

    shutil.copy(ROOT / "evaluations" / "cases" / "sky-good" / "art.md", proj)
    skills.read("vf-motion-design", None, proj)
    st_move = status(proj)
    assert st_move.stage == "movement" and "moves" in st_move.todo
    assert any("vf-motion-fx" in cmd for cmd in st_move.read)

