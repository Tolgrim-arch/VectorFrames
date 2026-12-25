"""Look at a lit place: its five moments painted in 3D by the browser of this machine, in one sheet.

    python -m vectorframes place console-shop                       # build/place/console-shop.png: dawn, morning, noon, afternoon, night
    python -m vectorframes place console-shop --moment night        # one, large
    python -m vectorframes place console-shop --weather storm --at 1.23        # with rain, storm, snow, fog, flood... or a meteor, tsunami, volcano, eclipse or zero-gravity, at that second
    python -m vectorframes place tokyo-street --celebration fireworks --at 1.9 # confetti, fireworks, coins, bills, money or party, at that second
    python -m vectorframes place old-street --destruction explosion --at 1.3    # something happens at second 1: explosion, fire, smoke, debris, cracks or earthquake
    python -m vectorframes place console-shop --fault blackout --at 1.9        # with a glitch, a blue screen, a blackout or a world in pixels, that happens at 1.0
    python -m vectorframes place my_place.py --vector               # a file with a function `place(light)`; painted as in previews and SVG

The 3D picture is the one of the video, so it is the one to judge. Any Chrome, Chromium or Edge will do, also the one that HyperFrames downloaded.
"""

from __future__ import annotations

import importlib.util
import io
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from vectorframes.composition import Composition, Scene, compile_hyperframes
from vectorframes.places import MOMENTS, Camera, Place, moment

_COMMANDS = ("chrome-headless-shell", "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge", "microsoft-edge")
_PLACES = ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
           "C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
_CACHES = ("~/.cache/hyperframes", "~/.cache/puppeteer", "~/.cache/ms-playwright", "~/Library/Caches/ms-playwright", "~/AppData/Local/ms-playwright", "/opt/pw-browsers")


def browser() -> str | None:
    """A Chrome of this machine: $VECTORFRAMES_BROWSER, one in the path, an installed one, or one downloaded by HyperFrames, Puppeteer or Playwright."""
    if (own := os.environ.get("VECTORFRAMES_BROWSER")) and Path(own).is_file():
        return own
    for name in _COMMANDS:
        if exe := shutil.which(name):
            return exe
    for p in _PLACES:
        if Path(p).is_file():
            return p
    for root in (Path(p).expanduser() for p in _CACHES):
        for name in ("chrome-headless-shell", "headless_shell", "chrome", "chrome-headless-shell.exe", "chrome.exe"):
            if root.is_dir() and (found := sorted(f for f in root.glob(f"**/{name}") if f.is_file())):
                return str(found[-1])
    return None


def shots(comp: Composition, times: Sequence[float]) -> list[bytes]:
    """The frames at these seconds as the browser paints them, which are those of the video. PNG. The video is written once and up to four browsers paint it."""
    exe = browser()
    if exe is None:
        raise RuntimeError("no Chrome, Chromium or Edge was found to paint in 3D: install one, set VECTORFRAMES_BROWSER, or look at the vector picture (--vector)")
    with tempfile.TemporaryDirectory() as tmp:
        page = compile_hyperframes(comp, tmp).read_text(encoding="utf-8")

        def paint(k: int) -> bytes:
            index, out = Path(tmp) / f"at{k}.html", Path(tmp) / f"shot{k}.png"
            index.write_text(page.replace("</body>", f"<script>vfSeek({times[k]:.4f})</script></body>"), encoding="utf-8")
            run = [exe, "--headless", "--no-sandbox", "--hide-scrollbars", "--mute-audio", "--disable-extensions", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--force-device-scale-factor=1",
                   f"--user-data-dir={tmp}/profile{k}", f"--window-size={comp.width},{comp.height}", "--virtual-time-budget=20000", "--enable-logging=stderr", f"--screenshot={out}", index.resolve().as_uri()]
            done = subprocess.run(run, capture_output=True, text=True, timeout=240, check=False)
            wrong = [x for x in done.stderr.splitlines() if "CONSOLE" in x and ("rror" in x or "places_gl" in x)]
            if wrong or not out.is_file():
                raise RuntimeError("the browser did not paint the place: " + ("\n".join(wrong) or done.stderr[-800:]))
            return out.read_bytes()

        with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as several:
            return list(several.map(paint, range(len(times))))


def shot(comp: Composition, t: float = 0.0) -> bytes:
    """One of `shots`."""
    return shots(comp, [t])[0]


def composition(place: Place, camera: Camera | None = None, dur: float = 1.0) -> Composition:
    return Composition(place.w, place.h, 30, [Scene("place", dur, background="#000000", elements=[place.element("p", dur, camera)])])


def builder(what: str) -> Callable[..., Place]:
    """How to build a place: a name of `scenery`, or a file with a function `place(light)`."""
    if not what.endswith(".py"):
        from vectorframes.scenery import scenery

        return lambda light: scenery(what, light)
    f = Path(what)
    if not f.is_file():
        raise ValueError(f"there is no file {f}")
    spec = importlib.util.spec_from_file_location(f.stem, f)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(f.resolve().parent))
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.pop(0)
    if not callable(getattr(mod, "place", None)):
        raise TypeError(f"{f} needs a function place(light) that returns a vectorframes.places.Place")
    return mod.place


def look(what: str, moments: Sequence[str] = (), out: str | Path | None = None, *, vector: bool = False, camera: Camera | None = None, someone: bool = True, at: float = 0.0, weather: str | None = None, destruction: str | None = None, fault: str | None = None, celebration: str | None = None) -> list[Path]:
    """The pictures of a place, and a sheet if there are several. A person stands in it, to judge sizes and the shadow. weather: any of `weather.KINDS` over it (an aurora is seen only at night, and a rainbow never), or one of the events of spectacle.py. destruction: what happens in it at second 1, and it is looked at a moment later if `at` is 0. fault: glitch, bluescreen, blackout or pixels, that happens at 1.0 s. celebration: confetti, fireworks, coins, bills, money or party in it."""
    from PIL import Image, ImageDraw

    from vectorframes.preview import frame_png

    build = builder(what)
    names = [moment(m).name for m in moments] or list(MOMENTS)
    folder = Path(out or "build/place")
    folder.mkdir(parents=True, exist_ok=True)
    stem, files, pictures = Path(what).stem.replace(" ", "-"), [], []
    if weather:
        from vectorframes import spectacle
        from vectorframes import weather as skies

        try:
            weather, sky_of = skies.kind_of(weather), skies.weather
        except ValueError as no:
            try:
                weather, sky_of = spectacle.kind_of(weather), spectacle.spectacle
            except ValueError as neither:
                raise ValueError(f"{no}; {str(neither).split(': use ')[-1]}") from None
        if not moments and weather in ("aurora", "rainbow"):                    # the hours at which it can be seen
            names = [n for n in names if (n == "night") == (weather == "aurora")]
        stem += f"-{weather}"
    if celebration:
        from vectorframes.celebration import celebration as party_of
        from vectorframes.celebration import kind_of as party_kind

        celebration = party_kind(celebration)
        stem += f"-{celebration}"

    if fault:
        from vectorframes import faults

        fault = faults.kind_of(fault)
        stem += f"-{fault}"

    if destruction:
        from vectorframes.destruction import destruction as wreck
        from vectorframes.destruction import kind_of as wreck_of

        destruction = wreck_of(destruction)
        stem, at = f"{stem}-{destruction}", at or {"explosion": 1.3, "cracks": 1.6}.get(destruction, 2.4)

    def ready(name: str) -> Composition:
        sky = sky_of(weather, name) if weather else None
        party = party_of(celebration, sky.light if sky else name) if celebration else None
        p = build(sky.light if sky else party.light if party else name)
        if someone and not p.figures:
            from vectorframes.irasuto import Irasuto

            p.stand(Irasuto("someone", x=0, y=0, size=1, hair="ponytail", top="tee", top_color="#f2b84f", bottom="shorts", bottom_color="#5a77a8", hair_color="#5b3a34", extras=("backpack",), finish="soft_chalk").feel("happy").pose("wave"),
                    *((next(iter(p.spots)), None) if p.spots else (0, 5)), 1.5)
        dur = max(1.0, at + 0.5)
        if destruction:
            return Composition(p.w, p.h, 30, [Scene("place", dur, background="#000000", elements=wreck(destruction, 1.0).over(p, dur, camera, sky=sky))])
        if fault:
            return Composition(p.w, p.h, 30, [Scene("place", max(4.0, dur), background="#000000", elements=faults.fault(fault, 1.0).over(p, max(4.0, dur), camera, weather=sky))])
        if party and not sky:
            return Composition(p.w, p.h, 30, [Scene("place", dur, background="#000000", elements=party.over(p, dur, camera))])
        behind = party.into(p, dur, camera) if party else []
        if behind:
            raise ValueError("fireworks do not go under a weather: give --weather or --celebration")
        if sky:
            return Composition(p.w, p.h, 30, [Scene("place", dur, background="#000000", elements=sky.over(p, dur, camera))])
        return composition(p, camera, dur)

    comps = [ready(name) for name in names]
    with ThreadPoolExecutor(1 if vector else min(4, os.cpu_count() or 1)) as several:       # a browser for each moment
        painted = list(several.map(lambda c: frame_png(c, at) if vector else shot(c, at), comps))
    for name, png in zip(names, painted, strict=True):
        files.append(folder / f"{stem}-{name}{'-vector' if vector else ''}.png")
        files[-1].write_bytes(png)
        pictures.append(Image.open(io.BytesIO(png)).convert("RGB"))
    if len(names) > 1:
        w = 1960 // len(names) - 8
        h = round(w * pictures[0].height / pictures[0].width)
        sheet = Image.new("RGB", (len(names) * (w + 8) + 8, h + 36), "#161616")
        d = ImageDraw.Draw(sheet)
        for i, (name, im) in enumerate(zip(names, pictures, strict=True)):
            sheet.paste(im.resize((w, h), Image.Resampling.LANCZOS), (8 + i * (w + 8), 28))
            d.text((10 + i * (w + 8), 8), name, fill="#dddddd")
        files.insert(0, folder / f"{stem}{'-vector' if vector else ''}.png")
        sheet.save(files[0])
    return files
