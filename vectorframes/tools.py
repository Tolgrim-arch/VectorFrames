"""ffmpeg and ffprobe without a system install, and `vectorframes setup`, which prepares a new machine.

The binaries (about 80 MB each, one per platform) are not in git. ffmpeg comes inside the `imageio-ffmpeg` wheel
(extra `media`). No maintained wheel ships ffprobe, so `setup` downloads a pinned build from the npm registry,
checks its SHA-512 and keeps it in `$VECTORFRAMES_TOOLS` (default `~/.cache/vectorframes/tools`).
A system ffmpeg or ffprobe always wins. Nothing here downloads outside `setup`.
"""

from __future__ import annotations

import base64
import hashlib
import io
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_ARCH = {"x86_64": "x64", "amd64": "x64", "aarch64": "arm64", "arm64": "arm64"}
# npm package @ffprobe-installer/<key>: version and the registry's sha512 integrity value
FFPROBE = {
    "linux-x64": ("5.2.0", "D3UeqTLYPNs7pBWPLUYGehPdRVqU8eACox4OZy3pZUZatxye2YKlvBwEfaLdL1v2Z4FOAlLUhms0kY8m8kqSRA=="),
    "linux-arm64": ("5.2.0", "X1VvWtlLs6ScP73biVLuHD5ohKJKsMTa0vafCESOen4mOoNeLAYbxOVxDWAdFz9cpZgRiloFj5QD6nDj8E28yQ=="),
    "darwin-x64": ("5.1.0", "J+YGscZMpQclFg31O4cfVRGmDpkVsQ2fZujoUdMAAYcP0NtqpC49Hs3SWJpBdsGB4VeqOt5TTm1vSZQzs1NkhA=="),
    "darwin-arm64": ("5.0.1", "vwNCNjokH8hfkbl6m95zICHwkSzhEvDC3GVBcUp5HX8+4wsX10SP3B+bGur7XUzTIZ4cQpgJmEIAx6TUwRepMg=="),
    "win32-x64": ("5.1.0", "jMGYeAgkrdn4e2vvYt/qakgHRE3CPju4bn5TmdPfoAm1BlX1mY9cyMd8gf5vSzI8gH8Zq5WQAyAkmekX/8TSTg=="),
}


def platform_key() -> str:
    machine = platform.machine().lower()
    return f"{sys.platform}-{_ARCH.get(machine, machine)}"


def _downloaded_ffprobe() -> Path:
    root = Path(os.environ.get("VECTORFRAMES_TOOLS", Path.home() / ".cache" / "vectorframes" / "tools"))
    version = FFPROBE.get(platform_key(), ("none",))[0]
    return root / f"ffprobe-{version}-{platform_key()}{'.exe' if sys.platform == 'win32' else ''}"


def find(name: str) -> str | None:
    """Path of `ffmpeg` or `ffprobe`: the system's, else the one `setup` installed, else None."""
    if exe := shutil.which(name):
        return exe
    if name == "ffprobe":
        p = _downloaded_ffprobe()
        return str(p) if p.is_file() else None
    try:
        from imageio_ffmpeg import get_ffmpeg_exe

        return get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        return None


def lacks(*wanted: str) -> list[str]:
    """Which of these programs (ffmpeg, ffprobe) and Python packages this machine does not have."""
    from importlib.util import find_spec

    return [n for n in wanted if (find(n) if n in ("ffmpeg", "ffprobe") else find_spec(n)) is None]


def need(*wanted: str) -> None:
    """All that a command uses, asked before it begins and answered at once: one missing thing after another costs a round each."""
    if out := lacks(*wanted):
        raise RuntimeError(f"this machine lacks {', '.join(out)}. One command installs all of it: python3 -m vectorframes setup")


def require(name: str) -> str:
    exe = find(name)
    if not exe:
        raise RuntimeError(f"{name} not found: run `python -m vectorframes setup`")
    return exe


def install_ffprobe() -> Path:
    key = platform_key()
    if key not in FFPROBE:
        raise RuntimeError(f"no bundled ffprobe for {key}: install ffmpeg with the system's package manager")
    version, want = FFPROBE[key]
    url = f"https://registry.npmjs.org/@ffprobe-installer/{key}/-/{key}-{version}.tgz"
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            data = r.read()
    except OSError as exc:
        raise RuntimeError(f"cannot download ffprobe from registry.npmjs.org: {exc}") from exc
    if base64.b64encode(hashlib.sha512(data).digest()).decode() != want:
        raise RuntimeError("the downloaded ffprobe failed the SHA-512 check")
    target = _downloaded_ffprobe()
    target.parent.mkdir(parents=True, exist_ok=True)
    member = "package/ffprobe" + (".exe" if sys.platform == "win32" else "")
    tmp = target.with_name(f"{target.name}.{os.getpid()}.tmp")
    with tarfile.open(fileobj=io.BytesIO(data)) as tf, tf.extractfile(member) as src, tmp.open("wb") as dst:
        shutil.copyfileobj(src, dst)
    tmp.chmod(0o755)
    tmp.replace(target)
    return target


# family as fontconfig names it: file, sha256. Only styles that ask for it use it; it is OFL, from the repository google/fonts
FONTS = {"Rounded Mplus 1c": ("mplusrounded1c/MPLUSRounded1c-ExtraBold.ttf", "990f04475a93ef0c7a3fadbaa3307d449172c75ca7c0f9bd754c614b93190e15"),
         "Bangers": ("bangers/Bangers-Regular.ttf", "4160a7311de9342674cce9160cde9fcbb30f48190397d86ff1b70b455af65824"),
         "Jersey 10": ("jersey10/Jersey10-Regular.ttf", "db9cbd091617048a145d249daa2b815fe7083be6ab66ac26626e21a4e01c3e82")}


def has_font(family: str) -> bool:
    if (_fonts_dir() / Path(FONTS[family][0]).name).is_file():
        return True
    return bool(shutil.which("fc-list")) and bool(subprocess.run(["fc-list", family], capture_output=True, text=True, check=False).stdout.strip())


def _fonts_dir() -> Path:
    home = Path.home()
    return home / "Library/Fonts" if sys.platform == "darwin" else home / "AppData/Local/Microsoft/Windows/Fonts" if sys.platform == "win32" else home / ".local/share/fonts"


def install_font(family: str) -> Path:
    path, want = FONTS[family]
    url = f"https://raw.githubusercontent.com/google/fonts/main/ofl/{path}"
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            data = r.read()
    except OSError as exc:
        raise RuntimeError(f"cannot download the font {family}: {exc}") from exc
    if hashlib.sha256(data).hexdigest() != want:
        raise RuntimeError(f"the font {family} changed at {url}: install it by hand from fonts.google.com")
    target = _fonts_dir() / Path(path).name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    if shutil.which("fc-cache"):
        subprocess.run(["fc-cache", "-f", str(target.parent)], check=False, capture_output=True)
    return target


def setup() -> int:
    """Install everything Python needs (in .venv unless one is active) plus ffprobe, then run doctor there."""
    python = Path(sys.executable)
    if sys.prefix == sys.base_prefix:
        venv = ROOT / ".venv"
        python = venv / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        usable = python.is_file() and not subprocess.call([str(python), "-m", "pip", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not usable and subprocess.call([sys.executable, "-m", "venv", "--clear", str(venv)]):
            raise RuntimeError("could not create .venv (on Debian/Ubuntu: sudo apt-get install -y python3-venv), then run setup again")
    if subprocess.call([str(python), "-m", "pip", "install", "--disable-pip-version-check", "-q", "-e", f"{ROOT}[all]"]):
        raise RuntimeError("pip could not install the dependencies (its message is above)")
    if not find("ffprobe"):
        print(f"ffprobe: {install_ffprobe()}")
    for family in FONTS:
        if not has_font(family):
            try:
                print(f"font {family}: {install_font(family)}")
            except RuntimeError as exc:                                        # the drawings fall back to Inter
                print(f"warning: {exc}")
    rc = subprocess.call([str(python), "-m", "vectorframes", "doctor"], cwd=ROOT)
    if python != Path(sys.executable):
        activate = ROOT / ".venv" / ("Scripts\\activate" if sys.platform == "win32" else "bin/activate")
        how = str(activate) if sys.platform == "win32" else f'. "{activate}"'
        print(f"\n`python -m vectorframes` finds .venv by itself. To run a script directly (python projects/<slug>/video.py), activate it first: {how}")
    return rc


def run_tests(what: list[str]) -> int:
    """pytest and ruff. With a file or two there is nothing to share between cores."""
    from importlib.util import find_spec

    if not find_spec("pytest"):
        raise RuntimeError("this environment has no pytest: python3 -m vectorframes setup")
    cores = ["-n", "auto"] if find_spec("xdist") and not what else []
    rc = subprocess.call([sys.executable, "-m", "pytest", "-q", *cores, *what], cwd=ROOT)
    return subprocess.call([sys.executable, "-m", "ruff", "check", "."], cwd=ROOT) or rc
