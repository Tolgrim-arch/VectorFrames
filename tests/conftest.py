"""`pytest` with the Python of the system lacks half of the packages and shows dozens of failures that are not real: it goes on inside .venv."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def pytest_configure(config):
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from vectorframes.__main__ import venv_python

    exe = venv_python(ROOT)
    if exe is None or os.environ.get("PYTEST_XDIST_WORKER"):
        return
    if capture := config.pluginmanager.getplugin("capturemanager"):
        capture.stop_global_capturing()
    print(f"tests: going on with {exe}", flush=True)
    rc = subprocess.call([str(exe), "-m", "pytest", *config.invocation_params.args], cwd=config.invocation_params.dir, env={**os.environ, "VECTORFRAMES_NO_VENV": "1"})
    os._exit(rc)
