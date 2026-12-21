"""Local speech models: install once from this repository's GitHub release, then work offline.

`vectorframes models install` downloads `faster-whisper-small.tar` from the `models-v1` release of
the VectorFrames repository, checks every file's SHA-256 and unpacks it into the models folder
(`$VECTORFRAMES_MODELS`, default `~/.cache/vectorframes/models`). `transcribe` finds it there.

Download uses the `gh` CLI if it is logged in (works for private repositories), otherwise a token
from `$GITHUB_TOKEN`/`$GH_TOKEN` with the GitHub API.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request
from pathlib import Path

REPO = os.environ.get("VECTORFRAMES_REPO", "Tolgrim-arch/VectorFrames")
TAG = "models-v1"
MODELS: dict[str, dict] = {
    "small": {
        "asset": "faster-whisper-small.tar",
        "dir": "faster-whisper-small",
        "sha256": {
            "config.json": "b55496ac7940a7ae47d2c01eab40edfd8701feec1229d9cce3b40014383fb828",
            "model.bin": "3e305921506d8872816023e4c273e75d2419fb89b24da97b4fe7bce14170d671",
            "tokenizer.json": "fb7b63191e9bb045082c79fd742a3106a12c99513ab30df4a0d47fa6cb6fd0ab",
            "vocabulary.txt": "34ce3fe1c5041027b3f8d42912270993f986dbc4bb34cf27f951e34a1e453913",
        },
    },
}


def models_dir() -> Path:
    return Path(os.environ.get("VECTORFRAMES_MODELS", Path.home() / ".cache" / "vectorframes" / "models"))


def find_model(name: str) -> str | None:
    """Local folder for a model name (or the path itself if `name` is an existing folder)."""
    if Path(name).is_dir():
        return str(Path(name))
    spec = MODELS.get(name)
    if spec:
        d = models_dir() / spec["dir"]
        if (d / "model.bin").is_file():
            return str(d)
    return None


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(folder: Path, name: str = "small") -> list[str]:
    """Names of files that are missing or whose hash does not match."""
    return [f for f, h in MODELS[name]["sha256"].items() if not (folder / f).is_file() or _sha(folder / f) != h]


def _download(asset: str, dest: Path) -> None:
    if shutil.which("gh"):
        r = subprocess.run(["gh", "release", "download", TAG, "-R", REPO, "-p", asset, "-D", str(dest.parent), "--clobber"],
                           capture_output=True, text=True, check=False)
        if r.returncode == 0:
            return
        err = r.stderr.strip()
    else:
        err = "gh CLI not found"
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError(f"cannot download {asset}: {err}. Log in with `gh auth login` or set GITHUB_TOKEN.")
    hdr = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
    with urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{REPO}/releases/tags/{TAG}", headers=hdr)) as r:
        rel = json.load(r)
    url = next((a["url"] for a in rel.get("assets", []) if a["name"] == asset), None)
    if not url:
        raise RuntimeError(f"release {TAG} of {REPO} has no asset {asset}: run the 'Publish models' workflow first")
    req = urllib.request.Request(url, headers={**hdr, "Accept": "application/octet-stream"})
    with urllib.request.urlopen(req) as r, dest.open("wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)


def install(name: str = "small", *, force: bool = False) -> Path:
    spec = MODELS[name]
    target = models_dir() / spec["dir"]
    if not force and target.is_dir() and not verify(target, name):
        return target
    models_dir().mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=models_dir()) as tmp:
        tar_path = Path(tmp) / spec["asset"]
        _download(spec["asset"], tar_path)
        with tarfile.open(tar_path) as tf:
            tf.extractall(tmp, filter="data")
        bad = verify(Path(tmp) / spec["dir"], name)
        if bad:
            raise RuntimeError(f"downloaded model failed the SHA-256 check: {bad}")
        if target.exists():
            shutil.rmtree(target)
        shutil.move(str(Path(tmp) / spec["dir"]), target)
    return target
