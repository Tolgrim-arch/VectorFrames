"""CLI: vectorframes build|preview|lint|render <script.py> (script must define `composition`)."""

from __future__ import annotations

import argparse
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

from vectorframes.composition import Composition, compile_hyperframes

HYPERFRAMES = "hyperframes@0.10.58"


def load(script: str) -> Composition:
    ns = runpy.run_path(script)
    comp = ns.get("composition")
    if not isinstance(comp, Composition):
        raise SystemExit(f"{script}: must define a module-level `composition` (vectorframes.Composition)")
    return comp


def _npx(args: list[str], cwd: Path) -> int:
    if shutil.which("npx") is None:
        print("npx not found: install Node.js >= 22 to use HyperFrames", file=sys.stderr)
        return 3
    return subprocess.call(["npx", "-y", HYPERFRAMES, *args], cwd=cwd)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="vectorframes")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("build", "preview", "lint", "render"):
        p = sub.add_parser(name)
        p.add_argument("script")
        p.add_argument("-o", "--out", default="build")
        if name == "preview":
            p.add_argument("--count", type=int, default=8)
        if name == "render":
            p.add_argument("--quality", default="standard")
    a = ap.parse_args(argv)
    comp = load(a.script)
    out = Path(a.out)
    if a.cmd == "preview":
        from vectorframes.preview import contact_sheet

        out.mkdir(parents=True, exist_ok=True)
        print(contact_sheet(comp, out / "sheet.png", count=a.count))
        return 0
    html = compile_hyperframes(comp, out)
    print(html)
    if a.cmd == "lint":
        return _npx(["lint"], out)
    if a.cmd == "render":
        return _npx(["render", "-o", "video.mp4", "--quality", a.quality], out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
