from vectorframes import models


def test_find_and_verify(tmp_path, monkeypatch):
    monkeypatch.setenv("VECTORFRAMES_MODELS", str(tmp_path))
    assert models.find_model("small") is None
    d = tmp_path / "faster-whisper-small"
    d.mkdir()
    (d / "model.bin").write_bytes(b"x")
    assert models.find_model("small") == str(d)
    assert "model.bin" in models.verify(d)  # wrong hash is detected
    assert models.find_model(str(d)) == str(d)
