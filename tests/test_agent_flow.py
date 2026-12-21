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
from test_story import BOARD, GOOD, SCRIPT

from vectorframes import cli
from vectorframes.align import estimate_words, save_words
from vectorframes.cli import main
from vectorframes.guide import Check, status
from vectorframes.project import TEMPLATES, find_voice, new_project, project_language, voice_files

ROOT = Path(__file__).resolve().parent.parent


def tone(path, seconds=1.0):
    n = int(16000 * seconds)
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, 16000, 0, "NONE", ""))
        w.writeframes(struct.pack(f"<{n}h", *(int(8000 * math.sin(i / 10)) for i in range(n))))
    return path


@pytest.fixture
def proj(tmp_path, monkeypatch):
    """A project with an approved script and storyboard, in a folder where it can be called by name."""
    monkeypatch.chdir(tmp_path)
    d = new_project("projects", "bread", language="en")
    (d / "script.md").write_text(SCRIPT.format(text=GOOD, engine="mystery"), encoding="utf-8")
    (d / "storyboard.md").write_text(BOARD, encoding="utf-8")
    return d


def record(d):
    tone(d / "audio" / "voice.wav")
    save_words(estimate_words(GOOD), d / "words.json")


def draw_all(d):
    code = TEMPLATES["video.py"].format(name="bread")
    scenes = "".join(f'@board.scene("{n}")\ndef _{n}(s):\n    return []\n\n' for n in ("hook", "flour", "truth"))
    (d / "video.py").write_text(code.replace("composition = board", scenes + "composition = board"), encoding="utf-8")


@pytest.mark.parametrize("argv,hint", [
    (["check", "nope"], "projects here: bread"),
    (["render", "nope"], "vectorframes new"),
    (["preview", "nope.py"], "not found"),
    (["intake", "bread"], "ask the user for the recording"),
    (["new", "Bad Name"], "lowercase"),
    (["new", "bread"], "already exists"),
    (["sfx", "render", "nope"], "sfx list"),
    (["models", "install", "nope"], "small"),
])
def test_expected_problems_say_what_to_do(proj, capsys, argv, hint):
    assert main(argv) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: ") and hint in err and "Traceback" not in err


def test_bug_in_video_script_keeps_its_traceback(proj, capsys):
    (proj / "video.py").write_text("x = {}\nx['missing']\n", encoding="utf-8")
    assert main(["build", "bread"]) == 2
    err = capsys.readouterr().err
    assert "Traceback" in err and "line 2" in err and "KeyError" in err


def test_scaffold_builds_before_the_voice_exists(proj):
    assert main(["build", "bread"]) == 0
    html = (proj / "build" / "index.html").read_text(encoding="utf-8")
    assert "vf_note" in html and "<audio" not in html


def test_stray_files_are_not_the_voice(proj):
    for n in (".gitkeep", ".DS_Store", "._voice.wav", "notes.txt"):
        (proj / "audio" / n).touch()
    assert voice_files(proj) == []
    tone(proj / "audio" / "voice.wav")
    assert find_voice(proj).name == "voice.wav"


def test_several_recordings_use_the_one_intake_measured(proj):
    for n in ("a.wav", "b.wav"):
        tone(proj / "audio" / n)
    with pytest.raises(RuntimeError, match="--audio"):
        find_voice(proj)
    (proj / "intake.json").write_text('{"audio": "C:\\\\rec\\\\b.wav"}', encoding="utf-8")
    assert find_voice(proj).name == "b.wav"


@pytest.mark.skipif(not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="needs ffmpeg")
def test_intake_keeps_an_outside_recording_and_uses_the_brief_language(proj, tmp_path, monkeypatch):
    from vectorframes import align

    seen = {}
    real = align.transcribe
    monkeypatch.setattr(align, "transcribe", lambda *a, **k: seen.update(k) or real(*a, **{**k, "backend": "align"}))
    assert main(["intake", "bread", "--audio", str(tone(tmp_path / "take1.wav", 12))]) == 0
    assert find_voice(proj) == proj / "audio" / "take1.wav"
    assert seen["language"] == project_language(proj) == "en"
    (proj / "audio" / "take1.wav").write_bytes(b"another take")
    assert main(["intake", "bread", "--audio", str(tmp_path / "take1.wav")]) == 2


def test_render_needs_voice_then_artwork(proj, monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(cli, "_npx", lambda args, cwd: calls.append(args) or 0)
    monkeypatch.setattr(cli, "verify_video", lambda path, comp: [])
    assert main(["render", "bread"]) == 1
    assert "not timed" in capsys.readouterr().err
    record(proj)
    assert main(["render", "bread"]) == 1
    assert "hook, flour, truth" in capsys.readouterr().err
    assert calls == []
    assert main(["render", "bread", "--quality", "draft"]) == 0
    draw_all(proj)
    assert main(["render", "bread"]) == 0
    assert "mix.m4a is missing" in capsys.readouterr().err
    assert len(calls) == 2 and "--quiet" in calls[-1]


def test_failed_render_leaves_no_old_video(proj, monkeypatch):
    record(proj)
    draw_all(proj)
    (proj / "build").mkdir()
    (proj / "build" / "video.mp4").write_bytes(b"old")
    monkeypatch.setattr(cli, "_npx", lambda args, cwd: 7)
    assert main(["render", "bread"]) == 7
    assert not (proj / "build" / "video.mp4").exists()


@pytest.mark.skipif(not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="needs ffmpeg")
def test_verify_video_measures_the_file(tmp_path):
    mp4 = tmp_path / "v.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=64x112:d=1:r=30", str(mp4)], check=True)
    comp = argparse.Namespace(width=64, height=112, duration=1.0, audio=None)
    assert cli.verify_video(mp4, comp) == []
    comp.audio, comp.duration, comp.width = "x", 5.0, 1080
    assert len(cli.verify_video(mp4, comp)) == 3


def test_status_walks_every_stage(proj, capsys):
    blank = new_project("projects", "blank")
    assert status(blank).stage == "script" and status(blank).problems
    assert "GATE 1" in status(proj).stage
    tone(proj / "audio" / "voice.wav")
    assert "vectorframes intake" in status(proj).todo
    record(proj)
    assert status(proj).stage == "scenes" and "hook" in status(proj).problems[0]
    draw_all(proj)
    assert status(proj).stage == "sound mix"
    (proj / "mix.m4a").touch()
    assert status(proj).stage == "scene review"
    (proj / "review" / "scene_01.png").touch()
    assert status(proj).stage == "render"
    (proj / "build").mkdir()
    (proj / "build" / "video.mp4").touch()
    assert "GATE 4" in status(proj).stage
    (proj / "storyboard.md").write_text(BOARD.replace("- Energy: 5\n", ""), encoding="utf-8")
    assert status(proj).stage == "storyboard"
    (proj / "script.md").write_text(SCRIPT.format(text=GOOD + " Trust the bread. It was never the bread.", engine="mystery"), encoding="utf-8")
    assert status(proj).stage == "intake" and status(proj).problems
    capsys.readouterr()
    assert main(["status"]) == 0
    out = capsys.readouterr().out
    assert "blank" in out and "bread" in out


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


def test_agents_skills_point_to_the_real_ones():
    def head(p):
        return p.read_text(encoding="utf-8").split("---\n")[1]

    real = {p.parent.name: p for p in (ROOT / ".claude" / "skills").glob("*/SKILL.md")}
    pointers = {p.parent.name: p for p in (ROOT / ".agents" / "skills").glob("*/SKILL.md")}
    assert real.keys() == pointers.keys()
    for n, p in pointers.items():
        assert head(p) == head(real[n]) and f".claude/skills/{n}/SKILL.md" in p.read_text(encoding="utf-8")
