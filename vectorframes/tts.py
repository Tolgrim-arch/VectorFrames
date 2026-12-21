"""Test voice with edge-tts (extra `voice`), to try scripts, timing and animation. Never for a published video:
`render` accepts it only with `--quality draft`.

edge-tts is a client of Microsoft Edge's online voices: it needs internet (speech.platform.bing.com) and the
service has no guarantee of staying available. Rendering stays offline: this only writes the voice-over file.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from urllib.request import getproxies, proxy_bypass

VOICES = {"es": "es-MX-DaliaNeural", "en": "en-US-AriaNeural"}
HOST = "speech.platform.bing.com"
FILE = "voice-edge-tts.mp3"


def spoken_text(script_md: str) -> str:
    """The narration without stage directions such as [pausa breve], which the voice would read aloud."""
    from vectorframes.project import narration_text

    return re.sub(r"[ \t]+", " ", re.sub(r"\[[^\]]*\]", " ", narration_text(script_md))).strip()


def _save(text: str, voice: str, rate: str, out: Path) -> None:
    try:
        import edge_tts
        from aiohttp import ClientError
        from edge_tts.exceptions import EdgeTTSException
    except ImportError as exc:
        raise RuntimeError("edge-tts is not installed: run `python -m vectorframes setup`") from exc
    if ca := os.environ.get("SSL_CERT_FILE"):  # edge-tts only trusts certifi; a VM behind a TLS proxy needs its own CA too
        from edge_tts import network

        network.SSL_CTX.load_verify_locations(ca)
    # its connection is wss://, for which the libraries ignore HTTPS_PROXY
    proxy = None if proxy_bypass(HOST) else getproxies().get("https")
    try:
        edge_tts.Communicate(text, voice, rate=rate, proxy=proxy).save_sync(str(out))
    except (EdgeTTSException, ClientError, OSError) as exc:
        raise RuntimeError(f"edge-tts failed (it needs internet access to {HOST}): {exc}") from exc


def synthesize(project: str | Path, *, voice: str | None = None, rate: str = "+0%") -> Path:
    """Write audio/voice-edge-tts.mp3 from script.md. Never replaces a recording the user delivered."""
    from vectorframes.project import project_language, voice_files

    d = Path(project)
    if other := [p.name for p in voice_files(d) if p.name != FILE]:
        raise RuntimeError(f"{d / 'audio'} already has a recording ({', '.join(other)}): move it away to use a test voice")
    lang = project_language(d)
    voice = voice or VOICES.get(lang.split("-")[0])
    if not voice:
        raise RuntimeError(f"no default voice for {lang!r}: choose one from `edge-tts --list-voices` and pass --voice <name>")
    text = spoken_text((d / "script.md").read_text(encoding="utf-8"))
    if not text:
        raise RuntimeError(f"{d / 'script.md'} has no narration yet")
    out = d / "audio" / FILE
    out.parent.mkdir(exist_ok=True)
    tmp = out.with_name(f".{FILE}")
    try:
        _save(text, voice, rate, tmp)
        tmp.replace(out)
    finally:
        tmp.unlink(missing_ok=True)
    (d / "words.json").unlink(missing_ok=True)  # it timed the previous audio; `status` now asks for intake
    return out
