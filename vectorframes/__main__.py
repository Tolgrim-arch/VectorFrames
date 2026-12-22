"""`python -m vectorframes`. Outside the virtual environment that `setup` made, it goes on inside it, so that no shell has to activate anything."""

import os
import subprocess
import sys
from pathlib import Path


def venv_python(root: Path) -> Path | None:
    """The Python of `root`/.venv when the current one is not in an environment. `VECTORFRAMES_NO_VENV=1` stays in the current one."""
    if sys.prefix != sys.base_prefix or os.environ.get("VECTORFRAMES_NO_VENV") or sys.argv[1:2] == ["setup"]:
        return None
    exe = root / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    ready = exe.is_file() and any((root / ".venv").glob("[Ll]ib*/**/site-packages/*vectorframes*"))
    return exe if ready else None


if __name__ == "__main__":
    if exe := venv_python(Path(__file__).resolve().parent.parent):
        raise SystemExit(subprocess.call([str(exe), "-m", "vectorframes", *sys.argv[1:]], env={**os.environ, "VECTORFRAMES_NO_VENV": "1"}))
    from vectorframes.cli import main

    raise SystemExit(main())
