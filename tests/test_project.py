from vectorframes.project import _expand, _variants, narration_text, new_project


def test_new_project_scaffold(tmp_path):
    d = new_project(tmp_path, "my-video", request="test")
    for f in ("brief.md", "script.md", "storyboard.md", "video.py", "sound_design.py"):
        assert (d / f).is_file()
    assert (d / "audio").is_dir()


def test_narration_section_only():
    md = "# Script\n## Hook (0–3 s)\nhook\n## Narration\n<!-- note -->\n**Hola** mundo.\n[pausa breve] Adiós.\n## Call to action\nsigue"
    assert narration_text(md) == "Hola mundo.\n[pausa breve] Adiós."


def test_spoken_equivalences():
    assert _expand(["100", "2d"]) == ["ciento", "dos", "d"]
    assert "pixelai" in _variants(["pixel", "ai"])
